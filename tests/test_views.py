"""tools/views.py: where a desktop puts a picture, which label can be read on it, and what a spoilt surface shows."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from unittest import mock

import numpy
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cuts
import readme
import views
from common.shell import Refused, digest

SIZE, SMALL = (2560, 1440), (1024, 768)
original = lambda name: cuts.picture(ROOT / f"wallpapers/{name}.jpg", name)


def drawn():
    """Every pixel says where it is: across in red, down in green."""
    across = numpy.broadcast_to(numpy.arange(2560) // 10, (1440, 2560))
    down = numpy.broadcast_to((numpy.arange(1440) // 6)[:, None], (1440, 2560))
    return Image.fromarray(numpy.stack([across, down, across * 0 + 99], axis=2).astype("uint8"))


class Folder(unittest.TestCase):
    """A repository with one design of two plain pictures, so a run takes a moment."""
    def setUp(self):
        there = tempfile.TemporaryDirectory()
        self.addCleanup(there.cleanup)
        self.root = Path(there.name)
        (self.root / "wallpapers").mkdir()
        (self.root / "docs").mkdir()
        shutil.copy(ROOT / "docs/quality.md", self.root / "docs")
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())
        self.listed["pairs"] = self.listed["pairs"][:1]
        self.listed["default"]["pair"] = self.name = self.listed["pairs"][0]["id"]
        del self.listed["pairs"][0]["labels"]
        self.save(self.listed)
        self.picture("light", Image.new("RGB", SIZE, "#E0E0E0"))
        self.picture("dark", Image.new("RGB", SIZE, "#202020"))
        for module in (views, cuts, readme):
            patch = mock.patch.object(module, "ROOT", self.root)
            patch.start()
            self.addCleanup(patch.stop)

    def save(self, listed):
        (self.root / "manifest.json").write_text(json.dumps(listed, indent=2) + "\n")

    def picture(self, mode, image):
        """A new original, and the manifest renewed for it. image: a picture, or the bytes of a file."""
        place = self.root / f"wallpapers/{self.name}-{mode}.jpg"
        place.write_bytes(image) if isinstance(image, bytes) else image.save(place, quality=100, subsampling=0)
        listed = json.loads((self.root / "manifest.json").read_bytes())
        self.listed["pairs"][0][mode]["master"]["sha256"] = listed["pairs"][0][mode]["master"]["sha256"] = digest(place.read_bytes())
        self.save(listed)

    def go(self, *words):
        """(how the command ends, what it says)"""
        said = StringIO()
        with mock.patch.object(sys, "argv", ["views.py", *words]), redirect_stderr(said), redirect_stdout(said):
            return views.main(), said.getvalue()

    def files(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}


class Places(unittest.TestCase):
    def test_the_parts_and_places_of_the_first_report(self):
        """docs/quality/wallpapers.md at 2bd25c6, measured with the drawing code of Impossible OS."""
        self.assertEqual(views.lay(SIZE, SMALL, "filled"), ((320, 0, 2240, 1440), (0, 0, 1024, 768)))
        self.assertEqual(views.lay(SIZE, SMALL, "stretched"), ((0, 0, 2560, 1440), (0, 0, 1024, 768)))
        self.assertEqual(views.lay(SIZE, SMALL, "fitted"), ((0, 0, 2560, 1440), (0, 96, 1024, 672)))
        self.assertEqual(views.lay(SIZE, SMALL, "centred"), ((768, 336, 1792, 1104), (0, 0, 1024, 768)))
        self.assertEqual(views.lay(SIZE, (3840, 2160), "centred"), ((0, 0, 2560, 1440), (640, 360, 3200, 1800)))

    def test_every_view_shows_the_right_part(self):
        picture = drawn()
        seen = {name: view for name, view, _, _ in views.views(picture)}
        # for a pixel of the view, the place in the picture that has to be there; None for the ground beside it
        whole = lambda wide, high: lambda x, y: (x * 2560 / wide, y * 1440 / high)
        moved = lambda dx, dy: lambda x, y: (x + dx, y + dy) if 0 <= x + dx < 2560 and 0 <= y + dy < 1440 else None
        want = {"whole": whole(*SIZE), "full-hd": whole(1920, 1080)}
        for w, h in views.SCREENS:
            on = f"-{w}x{h}"
            want |= {"stretched" + on: whole(w, h), "tiled" + on: lambda x, y: (x % 2560, y % 1440), "centred" + on: moved((2560 - w) // 2, (1440 - h) // 2)}
        want |= {f"{way}-{w}x{h}": whole(w, h) for way in ("filled", "fitted") for w, h in ((1920, 1080), (3840, 2160))}     # the same shape as the picture
        want["filled-1024x768"] = lambda x, y: (320 + x * 1.875, y * 1.875)
        want["fitted-1024x768"] = lambda x, y: (x * 2.5, (y - 96) * 2.5) if 96 <= y < 672 else None
        self.assertEqual(set(seen), set(want))
        self.assertEqual(len(want), 17)
        for name, view in seen.items():
            wide, high = view.size
            self.assertEqual(f"{wide}x{high}", {"whole": "2560x1440", "full-hd": "1920x1080"}.get(name, name.rpartition("-")[2]))
            for x in (0, 7, wide // 3, wide // 2, wide - 9, wide - 1):
                for y in (0, 95, 96, high // 3, high // 2, 672, high - 2, high - 1):
                    spot, got = want[name](x, y), view.getpixel((x, y))
                    if spot is None:
                        self.assertEqual(got, (0, 0, 0), (name, x, y))
                    else:
                        self.assertTrue(got[2] == 99 and abs(got[0] - spot[0] // 10) <= 1 and abs(got[1] - spot[1] // 6) <= 1, (name, x, y, got, spot))


class Drawn(Folder):
    def test_the_files_are_the_views_of_the_right_picture(self):
        self.picture("light", drawn())
        self.assertEqual(self.go("--out", "build/views"), (0, "34 views in build/views\n"))
        want = {f"{self.name}-{mode}-{name}.png": view for mode in ("light", "dark") for name, view, _, _ in views.views(cuts.picture(self.root / f"wallpapers/{self.name}-{mode}.jpg", mode))}
        made = {p.name: p for p in (self.root / "build/views").iterdir()}
        self.assertEqual(set(made), set(want))
        for name, view in want.items():
            with Image.open(made[name]) as image:
                self.assertEqual((image.size, image.tobytes()), (view.size, view.tobytes()), name)

    def test_a_folder_is_new_whole_and_under_build(self):
        (self.root / "build/there").mkdir(parents=True)
        before = self.files()
        for place in ("build/there", "../views", "/tmp/views-of-a-slip", "views", "build/../views", "wallpapers/views"):
            end, said = self.go("--out", place)
            self.assertEqual(end, 2, place)
            self.assertRegex(said, "^refused: .*(exists already|is not a file of build/)")
        (self.root / "build/file").write_text("x")
        self.assertEqual(self.go("--out", "build/file/views")[0], 2)
        (self.root / "build/file").unlink()
        usual, count = Image.Image.save, []

        def full(image, *more, **other):
            count.append(1)
            if len(count) == 20:
                raise OSError(28, "No space left on device")
            return usual(image, *more, **other)
        with mock.patch.object(Image.Image, "save", full):
            end, said = self.go("--out", "build/views")
        self.assertEqual((end, "No space left" in said), (2, True))
        self.assertEqual((self.files(), [p.name for p in (self.root / "build").iterdir()]), (before, ["there"]))


class Labels(Folder):
    def test_each_original_has_a_label_and_silk_by_night_a_white_one(self):
        """The command itself, on this repository: what every push runs."""
        done = subprocess.run([sys.executable, "tools/views.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        pairs = json.loads((ROOT / "manifest.json").read_bytes())["pairs"]
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, f"{2 * len(pairs)} pictures measured in 17 views each\n", ""))
        self.assertEqual(next(p for p in pairs if p["id"] == "silk")["labels"]["dark"]["colour"], "#FFFFFF")

    def test_the_ratios_of_the_standard(self):
        """Known pairs of WCAG 2.2: black and white are 21:1, and #767676 is the lightest grey that carries white text."""
        at = lambda colour: {label: one[0] for label, one in views.contrast(Image.new("RGB", SMALL, colour), (0, 0, *SMALL), 1).items()}
        self.assertAlmostEqual(at("black")["#FFFFFF"], 21, places=6)
        self.assertAlmostEqual(at("#767676")["#FFFFFF"], 4.54, delta=0.005)
        self.assertLess(at("#777777")["#FFFFFF"], 4.5)
        self.assertAlmostEqual(at("white")["#1B1B1B"], 17.22, delta=0.01)
        self.assertAlmostEqual(at("#FF0000")["#FFFFFF"], 3.998, delta=0.001)
        self.assertEqual(at("#1B1B1B")["#1B1B1B"], 1)
        self.assertEqual(views.contrast(Image.new("RGB", (3840, 2160)), (640, 360, 3200, 1800), 2), {})     # no icon stands on it

    def test_four_grounds(self):
        plain = lambda colour: Image.new("RGB", SIZE, colour)
        self.assertEqual(views.label(plain("#202020")), ({"colour": "#FFFFFF", "contrast": 16.2}, None))
        self.assertEqual(views.label(plain("#E0E0E0")), ({"colour": "#1B1B1B", "contrast": 13.0}, None))
        good, bad = views.label(plain("#7A7A7A"))     # 4.29 with white, 4.0 with dark
        self.assertEqual((good, "a white one reaches 4.2:1" in bad, "a dark one reaches 4.0:1" in bad), (None, True, True))
        both = plain("#101010")     # dark at the left, and bright where the smallest screen has its icons when the picture is centred
        ImageDraw.Draw(both).rectangle((700, 300, 1100, 1000), fill="#F0F0F0")
        good, bad = views.label(both)
        self.assertIsNone(good)
        self.assertRegex(bad, r"a white one reaches 1\.1:1 at \d+, \d+ under icon 1 in centred-1024x768 and a dark one reaches 1\.1:1 at \d+, \d+ under icon 1 in ")

    def test_a_bright_patch_is_named_with_its_place(self):
        self.assertEqual(self.go("--write")[0], 0)
        self.assertEqual(self.go("--check")[0], 0)
        patch = lambda x, y, size=5: ImageDraw.Draw(night).rectangle((x, y, x + size - 1, y + size - 1), fill="white")
        for x, y, icon in ((60, 50, 1), (60, 400, 5)):
            night = Image.new("RGB", SIZE, "#202020")
            patch(x, y)
            self.picture("dark", night)
            for word in ("--check", "--write"):
                before = self.files()
                end, said = self.go(word)
                self.assertEqual((end, self.files() == before), (1, True))
                at = views.lowest(cuts.picture(self.root / f"wallpapers/{self.name}-dark.jpg", "x"))["#FFFFFF"]
                self.assertEqual(views.contrast(cuts.picture(self.root / f"wallpapers/{self.name}-dark.jpg", "x"), (0, 0, *SIZE), 1)["#FFFFFF"][2], icon)
                self.assertIn(f"wallpapers/{self.name}-dark.jpg has no label that can be read everywhere: a white one reaches 1.0:1 at {at[1][0]}, {at[1][1]} under icon {at[2]} in {at[3]}", said)
        for x, y in ((210, 50), (60, 860)):     # beside the cells and below them, in every view that shows the picture as large as it is or smaller
            night = Image.new("RGB", SIZE, "#202020")
            patch(x, y)
            seen = {name: views.contrast(view, place, scale)["#FFFFFF"][0] for name, view, place, scale in views.views(night) if name in ("whole", "tiled-1024x768", "tiled-1920x1080", "tiled-3840x2160")}
            self.assertGreater(min(seen.values()), 16, seen)
        view = Image.new("RGB", (3840, 2160), "#202020")     # twice as large: the last pixel of the fifth cell, and the first beside it
        view.putpixel((207, 855), (255, 255, 255))
        self.assertEqual(views.contrast(view, (0, 0, 3840, 2160), 2)["#FFFFFF"], (1.0, (207, 855), 5))
        for spot in ((208, 855), (207, 856), (15, 16), (16, 15)):
            view = Image.new("RGB", (3840, 2160), "#202020")
            view.putpixel(spot, (255, 255, 255))
            self.assertGreater(views.contrast(view, (0, 0, 3840, 2160), 2)["#FFFFFF"][0], 16, spot)


class Written(Folder):
    TABLE = "| Picture | Label | Lowest contrast |\n| --- | --- | --- |\n| Silk, day | `#1B1B1B` | 13.0:1 |\n| Silk, night | `#FFFFFF` | 16.2:1 |\n"
    LABELS = {"light": {"colour": "#1B1B1B", "contrast": 13.0}, "dark": {"colour": "#FFFFFF", "contrast": 16.2}}

    def test_what_was_measured_is_read_back_and_nothing_else_changes(self):
        self.assertEqual(self.go("--write")[0], 0)
        now = json.loads((self.root / "manifest.json").read_bytes())
        self.assertEqual(now["pairs"][0].pop("labels"), self.LABELS)
        self.assertEqual(now, self.listed)
        self.assertEqual(readme.quality(True), 0)
        self.assertIn(self.TABLE, (self.root / "docs/quality.md").read_text())
        before, times = self.files(), (self.root / "manifest.json").stat().st_mtime_ns
        self.assertEqual((self.go("--write")[0], readme.quality(True), self.files() == before, (self.root / "manifest.json").stat().st_mtime_ns), (0, 0, True, times))

    def test_a_wrong_label_is_named_and_written_again(self):
        self.go("--write")
        right = json.loads((self.root / "manifest.json").read_bytes())
        readme.quality(True)
        patch = mock.patch.object(views, "measure", return_value=views.measure(right, self.root))     # the pictures stay the same here
        patch.start()
        self.addCleanup(patch.stop)

        def wrong(change):
            listed = copy.deepcopy(right)
            change(listed["pairs"][0])
            self.save(listed)
        night = lambda **more: lambda pair: pair["labels"]["dark"].update(more)
        for change in (night(colour="#1B1B1B"), night(contrast=16.1), night(contrast="16.2"), night(contrast=True), night(contrast=None), night(colour=None), night(colour=["#FFFFFF"]), night(more=1),
                       lambda pair: pair.pop("labels"), lambda pair: pair["labels"].pop("dark"), lambda pair: pair.update(labels=[]), lambda pair: pair.update(labels={"light": 1, "dark": 2})):
            wrong(change)
            end, said = self.go("--check")
            self.assertEqual((end, said), (1, f"manifest.json: the labels of {self.name} are not the measured ones: python3 tools/views.py --write\n"))
            self.assertEqual(self.go("--write")[0], 0)
            self.assertEqual(json.loads((self.root / "manifest.json").read_bytes()), right)
        for change in (night(contrast="16.2"), night(contrast=4.4), night(contrast=22.0), night(contrast=17), night(colour="#000000"), night(more=1), lambda pair: pair.pop("labels"), lambda pair: pair.update(labels=[])):
            wrong(change)
            self.assertRaisesRegex(Refused, f"{self.name} has no sound label for dark|{self.name} has no sound label for light", readme.quality, True)
        wrong(night(contrast=9.0))     # sound, and not the one of the table
        with redirect_stderr(StringIO()) as said:
            self.assertEqual(readme.quality(False), 1)
        self.assertIn("docs/quality.md is out of date", said.getvalue())

    def test_a_run_that_breaks_off_leaves_whole_files_and_the_next_completes_it(self):
        usual = Path.write_text

        def full(name):
            def write(path, content, *more, **other):
                if path.name.startswith(name):
                    usual(path, content[:40])
                    raise OSError(28, "No space left on device")
                return usual(path, content, *more, **other)
            return mock.patch.object(Path, "write_text", write)
        before = self.files()
        with full("manifest"):
            end, said = self.go("--write")
        self.assertEqual((end, "No space left" in said, self.files() == before), (2, True, True))
        with mock.patch.object(Path, "replace", side_effect=PermissionError(13, "Permission denied")):
            self.assertEqual(self.go("--write")[0], 2)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.go("--write")[0], 0)     # killed here, before the table
        half = self.files()
        with redirect_stderr(StringIO()):
            self.assertEqual(readme.quality(False), 1)
        with full("quality"):
            self.assertRaisesRegex(OSError, "No space left", readme.quality, True)
        self.assertEqual(self.files(), half)
        self.assertEqual((readme.quality(True), readme.quality(False)), (0, 0))

    def test_the_rows_of_family_json_repair_both_in_one_go(self):
        """The real tools/drift.py on a copy with one design."""
        for name in ("tools", "family.json", "README.md", "release.json"):
            (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name, **({"ignore": shutil.ignore_patterns("node_modules", "__pycache__")} if (ROOT / name).is_dir() else {}))
        family = json.loads((self.root / "family.json").read_text())
        family["rows"] = [r for r in family["rows"] if r["name"] in ("labels", "readme")]
        self.assertEqual([r["name"] for r in family["rows"]], ["labels", "readme"])     # the table is made from the labels
        (self.root / "family.json").write_text(json.dumps(family))
        self.go("--write")
        subprocess.run([sys.executable, "-B", "tools/readme.py", "--write"], cwd=self.root, check=True)
        right = self.files()
        listed = json.loads(right["manifest.json"])
        listed["pairs"][0]["labels"]["dark"]["contrast"] = 9.0
        del listed["pairs"][0]["labels"]["light"]
        self.save(listed)
        table = self.root / "docs/quality.md"
        table.write_text(table.read_text().replace("`#FFFFFF` | 1", "`#FFFFFF` | 2"))

        def look(*words):
            done = subprocess.run([sys.executable, "tools/drift.py", "--report", "report", *words], cwd=self.root, capture_output=True, text=True)
            return done.returncode, {r["name"]: r["state"] for r in json.loads((self.root / "report").read_text())}
        self.assertEqual(look(), (1, {"labels": "changed", "readme": "changed"}))
        self.assertEqual(look("--repair")[0], 0)
        (self.root / "report").unlink()
        self.assertEqual({k: v for k, v in self.files().items() if "__pycache__" not in k}, right)
        self.assertEqual(look(), (0, {"labels": "in step", "readme": "in step"}))


class Surface(Folder):
    def test_a_spoilt_surface_is_refused_by_name_and_place(self):
        """Faultline by day is the hardest: grain hides most. The originals themselves are measured by --check above."""
        def low(image):
            out = BytesIO()
            image.save(out, "JPEG", quality=30)
            return out.getvalue()

        def half(turned):
            def darker(image):
                pixels = numpy.asarray(image).astype(int)
                pixels[(slice(700, None),) if turned else (slice(None), slice(1300, None))] -= 4
                return Image.fromarray(pixels.clip(0, 255).astype("uint8"))
            return darker
        few = lambda image: image.point([v // 8 * 8 for v in range(256)] * 3)

        def sold(image):     # and saved as an original is
            out = BytesIO()
            few(image).save(out, "JPEG", quality=95, subsampling=0)
            return out.getvalue()
        for name, spoil, what in (("faultline-light", low, r"blocks (across|down) \([\d.]+, the limit is 1.8\)"), ("silk-dark", low, r"blocks (across|down) \([\d.]+, the limit is 1.8\)"),
                                  ("faultline-light", few, r"steps (across|down), the first at \d+, \d+ \([\d.]+, the limit is 0.006\)"), ("silk-dark", sold, r"steps (across|down), the first at \d+, \d+ \("), ("strata-dark", sold, r"steps "),
                                  ("silk-light", half(False), r"a seam at column 1300 \(4, the limit is 3.5\)"), ("silk-light", half(True), r"a seam at row 700 \(4, the limit is 3.5\)")):
            sound = original(name)
            self.assertEqual(views.flaws(sound), [])
            mode = name.rpartition("-")[2]
            self.picture(mode, spoil(sound))
            path = f"wallpapers/{self.name}-{mode}.jpg"
            every = [("--surface", path), ("--surface",), ("--check",), ("--write",)]
            for words in every if (name, spoil) == ("silk-dark", low) else every[:1] if name == "faultline-light" else every[::2]:
                end, said = self.go(*words)
                self.assertEqual(end, 1, (name, words))
                self.assertRegex(said, f"(?m)^{path} has {what}", (name, words))
            self.assertNotIn("labels", json.loads((self.root / "manifest.json").read_bytes())["pairs"][0])
            self.picture(mode, Image.new("RGB", SIZE, "#E0E0E0" if mode == "light" else "#202020"))

    def test_a_bad_file_is_refused_by_every_command(self):
        sound = original("silk-dark")
        out = BytesIO()
        sound.save(out, "JPEG", quality=95)
        good, png = out.getvalue(), BytesIO()
        sound.resize((64, 36)).save(png, "PNG")
        wide = lambda *size: (lambda b: (Image.new("L", size).save(b, "JPEG"), b.getvalue())[1])(BytesIO())
        place = self.root / f"wallpapers/{self.name}-dark.jpg"     # the last one
        middle = bytes([good[len(good) // 2] ^ 1])
        for content, what in ((good[:len(good) // 2], "is no whole JPEG"), (good[:len(good) // 2] + middle + good[len(good) // 2 + 1:], "differs from the manifest"), (png.getvalue(), "is no whole JPEG"), (b"", "is no whole JPEG"),
                              (wide(8193, 8), "is 8193 x 8, more than 8192 on a side"), (wide(8, 8193), "is 8 x 8193, more than 8192 on a side")):
            self.picture("dark", good if "differs" in what else content)
            place.write_bytes(content)
            before = self.files()
            named = [] if "differs" in what else [("--surface", f"wallpapers/{self.name}-light.jpg", f"wallpapers/{self.name}-dark.jpg")]     # of a file that is named nothing is known
            for words in (("--check",), ("--write",), ("--surface",), ("--out", "build/views"), *named):
                end, said = self.go(*words)
                self.assertEqual((end, self.files() == before), (2, True), (what, words))
                self.assertRegex(said, f"^refused: wallpapers/{self.name}-dark.jpg {what}")
            self.assertEqual([*(self.root / "build").iterdir()], [])
            (self.root / "build").rmdir()
        for size in ((8192, 16), (16, 8192)):
            place.write_bytes(wide(*size))
            self.assertEqual(cuts.picture(place, "large").size, size)
        for size in ((8193, 8), (8, 8193)):
            place.write_bytes(wide(*size))
            with mock.patch.object(Image.Image, "convert", side_effect=AssertionError("decoded")):
                self.assertRaisesRegex(Refused, "more than 8192", cuts.picture, place, "huge")

    def test_a_file_is_named_inside_this_folder(self):
        for path in ("../picture.jpg", "/etc/hostname", "wallpapers/../../x.jpg"):
            end, said = self.go("--surface", path)
            self.assertEqual((end, said), (2, f"refused: {path!r} is not a file of ./\n"))
        self.assertEqual(self.go("--surface", "wallpapers/nobody.jpg")[0], 2)


if __name__ == "__main__":
    unittest.main()
