"""tools/views.py: where a desktop puts a picture, which label can be read on it, and what a spoilt surface shows."""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from unittest import mock

import numpy
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cuts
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
        for module in (views, cuts):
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
        try:
            size = list(Image.open(BytesIO(place.read_bytes())).size)
        except OSError:
            size = list(SIZE)
        for one in (self.listed, listed):
            one["pairs"][0][mode]["master"] |= {"sha256": digest(place.read_bytes()), "size": size}
        self.save(listed)

    def tall(self, mode, image):
        """A tall original of the design, and the manifest renewed for it."""
        path = f"wallpapers/phone/{self.name}-{mode}.jpg"
        (self.root / "wallpapers/phone").mkdir(exist_ok=True)
        image.save(self.root / path, quality=100, subsampling=0)
        listed = json.loads((self.root / "manifest.json").read_bytes())
        for one in (self.listed, listed):
            one["pairs"][0]["phone"] = True
            one["pairs"][0][mode]["phone"] = {"path": path, "sha256": digest((self.root / path).read_bytes()), "bytes": (self.root / path).stat().st_size, "size": cuts.TALL}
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

    def test_a_picture_of_any_shape_is_laid_and_drawn(self):
        for size in ((3440, 1440), (3000, 2000), (2561, 1441), (2560, 1600), (8192, 1440), (2560, 8192), (4096, 2731)):
            for screen in views.SCREENS:
                for way in ("filled", "stretched", "fitted", "centred"):
                    part, place = views.lay(size, screen, way)
                    self.assertTrue(0 <= part[0] < part[2] <= size[0] and 0 <= part[1] < part[3] <= size[1], (size, screen, way, part))
                    self.assertTrue(0 <= place[0] < place[2] <= screen[0] and 0 <= place[1] < place[3] <= screen[1], (size, screen, way, place))
        self.assertEqual(views.lay((3000, 2000), SMALL, "fitted"), ((0, 0, 3000, 2000), (0, 42, 1024, 725)))
        self.assertEqual(views.lay((3440, 1440), (1920, 1080), "filled"), ((440, 0, 3000, 1440), (0, 0, 1920, 1080)))
        self.assertEqual(views.label(Image.new("RGB", (3440, 1440), "#202020")), ({"colour": "#FFFFFF", "contrast": 16.2}, None, []))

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

    def test_each_pixel_is_the_one_of_its_filter(self):
        """Noise, against the two filters written out: box for stretched and fitted, a tent for the others that are scaled."""
        noise = numpy.random.default_rng(3).integers(0, 256, (1440, 2560)).astype("float32")
        seen = {name: numpy.asarray(view.convert("L"), dtype="float32") for name, view, _, _ in views.views(Image.fromarray(noise.astype("uint8")).convert("RGB"))}

        def scaled(old, size, start, end, filter):
            """The rows of old between start and end as size new ones: each is the mean of those under its filter, by their weight."""
            scale = (end - start) / size
            wide = max(1, scale)
            middle = start + (numpy.arange(size) + 0.5) * scale
            total = weight = 0
            for step in range(int(2 * wide) + 2):     # every old row that can be under it
                row = numpy.floor(middle - wide).astype(int) + step
                away = (row + 0.5 - middle) / wide
                w = ((away > -0.5) & (away <= 0.5)).astype(float) if filter == "box" else numpy.maximum(0, 1 - abs(away))
                w = (w * (row >= 0) * (row < len(old)))[:, None]
                total, weight = total + w * old[row.clip(0, len(old) - 1)], weight + w
            return total / weight
        for name, filter, part, size, rows in (("full-hd", "tent", (0, 2560), (1920, 1080), slice(None)), ("filled-1024x768", "tent", (320, 2240), (1024, 768), slice(None)), ("filled-3840x2160", "tent", (0, 2560), (3840, 2160), slice(None)),
                                               ("stretched-1024x768", "box", (0, 2560), (1024, 768), slice(None)), ("stretched-1920x1080", "box", (0, 2560), (1920, 1080), slice(None)), ("stretched-3840x2160", "box", (0, 2560), (3840, 2160), slice(None)),
                                               ("fitted-1024x768", "box", (0, 2560), (1024, 576), slice(96, 672))):
            for one, close in ((filter, True), ("tent" if filter == "box" else "box", False)):
                want = scaled(scaled(noise, size[1], 0, 1440, one).T, size[0], *part, one).T
                self.assertEqual(abs(seen[name][rows] - want).max() <= 2, close, (name, one))


def spotted(*spots, ground="#202020"):
    """A tall picture with boxes: (left, top, right, bottom, colour)."""
    picture = Image.new("RGB", tuple(cuts.TALL), ground)
    for *box, colour in spots:
        picture.paste(colour, box)
    return picture


class Clock(Folder):
    """In pixels of the picture the clock lies between these: left, top, right, bottom. The short phone cuts 280 rows above and below."""
    BOXES = {(1170, 2532): (144, 251, 1296, 874), (1080, 2400): (158, 250, 1282, 874), (1080, 1920): (144, 485, 1296, 997)}

    def test_a_quiet_picture_passes(self):
        for ground in ("#202020", "#E0E0E0"):
            self.assertEqual(views.clock(spotted(ground=ground)), (None, []), ground)

    def test_the_limit(self):
        """The dark patch leaves only a white clock, and the grey one decides for it."""
        for grey, good in (("#949494", True), ("#959595", False)):     # 3.03 and 2.99
            bad, _ = views.clock(spotted((400, 500, 700, 600, "#1B1B1B"), (400, 700, 700, 800, grey)))
            self.assertEqual(bad is None, good, bad)
        self.assertIn("a white one reaches 2.99:1", bad)
        quiet = spotted(ground="#949494")
        least = max(min(one[label][0] for name, view, place, scale in views.phones(quiet) for one in [views.contrast(view, place, scale)]) for label in views.LABELS)
        for limit, good in ((least, True), (math.nextafter(least, 99), False)):     # the limit itself passes, and the next number does not
            with mock.patch.object(views, "LARGE", limit):
                self.assertEqual(views.clock(quiet)[0] is None, good, limit)

    def test_the_box_of_each_phone(self):
        """A feature that reaches 6 pixels into the box from any side is found, and one that ends 4 before it is not."""
        both = lambda x0, y0, x1, y1: ((x0, y0, x1, (y0 + y1) // 2, "#FFFFFF"), (x0, (y0 + y1) // 2, x1, y1, "#1B1B1B"))
        for screen, (left, top, right, bottom) in self.BOXES.items():
            with mock.patch.object(views, "PHONES", (screen,)):
                for x0, y0, x1, y1, dx, dy in ((left - 34, 600, left + 6, 660, -10, 0), (right - 6, 600, right + 34, 660, 10, 0)):
                    self.assertIsNotNone(views.clock(spotted(*both(x0, y0, x1, y1)))[0], (screen, x0))
                    self.assertIsNone(views.clock(spotted(*both(x0 + dx, y0, x1 + dx, y1)))[0], (screen, x0, dx))
                across = lambda y0, y1: ((600, y0, 660, y1, "#FFFFFF"), (660, y0, 720, y1, "#1B1B1B"))
                for y0, y1, dy in ((top - 34, top + 6, -10), (bottom - 6, bottom + 34, 10)):
                    self.assertIsNotNone(views.clock(spotted(*across(y0, y1)))[0], (screen, y0))
                    self.assertIsNone(views.clock(spotted(*across(y0 + dy, y1 + dy)))[0], (screen, y0, dy))

    def test_a_feature_behind_one_clock_alone(self):
        for name, spots in (("1080x1920", ((600, 900, 660, 960, "#FFFFFF"), (660, 900, 720, 960, "#1B1B1B"))), ("1170x2532", ((146, 300, 152, 360, "#FFFFFF"), (146, 360, 152, 420, "#1B1B1B")))):
            bad, where = views.clock(spotted(*spots))
            self.assertEqual({view for view, _, _ in where}, {name}, bad)
        # The box of the middle phone reaches one row further up than the others. On this grey only a dark clock is good.
        bad, where = views.clock(spotted((0, 0, 1440, 250, "#000000"), ground="#959595"))
        self.assertIn(("1080x2400", "dark-clock"), {(view, what) for view, what, _ in where}, bad)
        with mock.patch.object(views, "PHONES", tuple(s for s in views.PHONES if s != (1080, 2400))):
            self.assertEqual(views.clock(spotted((0, 0, 1440, 250, "#000000"), ground="#959595")), (None, []))

    def test_one_colour_for_all_phones(self):
        """Above, only the tall phones have their clock; below, only the short one. Each half alone is fine."""
        above, below = (0, 0, 1440, 440, "#FFFFFF"), (0, 900, 1440, 1100, "#1B1B1B")
        ground = "#808080"     # a dark clock has 4.3, a white one 3.9
        for spots in ((above,), (below,)):
            self.assertIsNone(views.clock(spotted(*spots, ground=ground))[0], spots)
        bad, where = views.clock(spotted(above, below, ground=ground))
        self.assertRegex(bad, r"a white one reaches 1\.\d+:1 at \d+, \d+ on a phone of 1\d+x2\d+ and a dark one reaches 1\.\d+:1 at \d+, \d+ on a phone of 1080x1920, not 3:1")

    def test_the_command_names_and_shows_the_place(self):
        self.tall("light", spotted((400, 600, 430, 630, "#FFFFFF"), (430, 600, 460, 630, "#1B1B1B")))
        self.tall("dark", spotted())
        self.assertEqual(self.go("--write")[0], 1)
        end, said = self.go("--check", "--faults", "build/clock")
        self.assertEqual(end, 1)
        self.assertRegex(said, rf"wallpapers/phone/{self.name}-light\.jpg has no clock that can be read on every phone: a white one reaches 1\.\d+:1 at \d+, \d+ on a phone of \d+x\d+ and a dark one reaches 1\.\d+:1 ")
        made = sorted((self.root / "build/clock").iterdir())
        self.assertEqual(len(made), 2)
        for path, colour in zip(made, ((27, 27, 27), (255, 255, 255))):     # dark-clock, white-clock
            name = re.fullmatch(rf"{self.name}-light-phone-(\d+)x(\d+)-(dark|white)-clock-(\d+)-(\d+)\.png", path.name)
            x, y = int(name[4]), int(name[5])
            with Image.open(path) as cut:
                self.assertEqual(cut.size, (256, 256))
                self.assertTrue(all(abs(a - b) < 12 for a, b in zip(cut.getpixel((x - max(0, x - 128), y - max(0, y - 128))), colour)), (path.name, cut.getpixel((128, 128))))

    def test_all_commands_know_a_tall_picture(self):
        self.tall("light", spotted(ground="#E0E0E0"))
        self.tall("dark", spotted())
        self.assertEqual(self.go("--write"), (0, "2 pictures measured in 17 views each, and 2 tall ones on 3 phones\n"))
        self.assertEqual(self.go("--check")[0], 0)
        self.assertEqual(self.go("--surface"), (0, "4 surfaces are sound\n"))
        self.assertEqual(self.go("--out", "build/all"), (0, "40 views in build/all\n"))
        for screen in views.PHONES:
            with Image.open(self.root / "build/all/{}-dark-phone-{}x{}.png".format(self.name, *screen)) as image:
                self.assertEqual((image.size, image.getextrema()), (screen, ((32, 32),) * 3))
        seam = spotted((720, 0, 1440, 3120, "#262626"))
        self.tall("dark", seam)
        for words in (["--check"], ["--surface"], ["--surface", f"wallpapers/phone/{self.name}-dark.jpg"]):
            end, said = self.go(*words)
            self.assertEqual(end, 1, said)
            self.assertIn(f"wallpapers/phone/{self.name}-dark.jpg has a seam at column 720", said)
        before = self.files()
        spotted().save(self.root / f"wallpapers/phone/{self.name}-dark.jpg", quality=90)     # by mistake
        for words in (["--check"], ["--write"], ["--surface"], ["--surface", f"wallpapers/phone/{self.name}-dark.jpg"], ["--out", "build/no"], ["--same"]):
            if words == ["--same"]:
                self.commit()
            end, said = self.go(*words)
            self.assertEqual((end, "wallpapers/phone/{}-dark.jpg differs from the manifest".format(self.name) in said), (2, True), (words, said))
        self.assertEqual(self.files().keys() - before.keys(), {p for p in self.files() if p.startswith(".git/")})

    def commit(self):
        for words in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", *words], cwd=self.root, check=True)

    def test_tall_pictures_are_compared_with_a_commit(self):
        path = f"wallpapers/phone/{self.name}"
        self.commit()     # from before there were any
        self.tall("light", spotted(ground="#E0E0E0"))
        self.tall("dark", spotted())
        end, said = self.go("--same")
        self.assertEqual((end, said.count("not in HEAD, so there is nothing to compare")), (0, 2), said)
        self.commit()
        end, said = self.go("--same")
        self.assertEqual((end, said.count("as large as before")), (0, 4), said)
        self.tall("dark", spotted((200, 1500, 500, 1800, "#A04040")))
        end, said = self.go("--same", "--faults", "build/same")
        self.assertEqual(end, 1)
        self.assertIn(f"{path}-dark.jpg is another picture than in HEAD", said)
        self.assertEqual({p.name.split("-")[3] for p in (self.root / "build/same").iterdir()}, {"new", "old", "difference"})
        listed = json.loads((self.root / "manifest.json").read_bytes())
        for mode in ("light", "dark"):
            del listed["pairs"][0][mode]["phone"]
        del listed["pairs"][0]["phone"]
        self.save(listed)
        end, said = self.go("--same")
        self.assertEqual((end, said.count("is in HEAD, and not here")), (1, 2), said)
        self.tall("light", spotted(ground="#E0E0E0"))
        self.tall("dark", spotted())
        whole = (self.root / f"{path}-dark.jpg").read_bytes()
        (self.root / f"{path}-dark.jpg").write_bytes(whole[:-900])
        self.commit()
        (self.root / f"{path}-dark.jpg").write_bytes(whole)
        end, said = self.go("--same")
        self.assertEqual(end, 2)
        self.assertIn(f"{path}-dark.jpg of HEAD", said)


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
            for place in ("build/views", "build/review/new/views"):
                count.clear()
                end, said = self.go("--out", place)
                self.assertEqual((end, "No space left" in said), (2, True))
                self.assertEqual((self.files(), [p.name for p in (self.root / "build").iterdir()]), (before, ["there"]))


class Labels(Folder):
    def test_each_original_has_a_label_and_silk_by_night_a_white_one(self):
        """The command itself, on this repository: what every push runs."""
        done = subprocess.run([sys.executable, "tools/views.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        pairs = json.loads((ROOT / "manifest.json").read_bytes())["pairs"]
        tall = 2 * sum(p.get("phone", False) for p in pairs)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, f"{2 * len(pairs)} pictures measured in 17 views each{f', and {tall} tall ones on 3 phones' if tall else ''}\n", ""))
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
        self.assertEqual(views.label(plain("#202020")), ({"colour": "#FFFFFF", "contrast": 16.2}, None, []))
        self.assertEqual(views.label(plain("#767676")), ({"colour": "#FFFFFF", "contrast": 4.5}, None, []))     # 4.542
        self.assertIsNone(views.label(plain("#777777"))[0])     # 4.478, which is 4.5 when it is rounded
        self.assertIn("a white one reaches 4.4:1", views.label(plain("#777777"))[1])
        self.assertEqual(views.label(plain("#E0E0E0")), ({"colour": "#1B1B1B", "contrast": 13.0}, None, []))
        good, bad, _ = views.label(plain("#7A7A7A"))     # 4.29 with white, 4.0 with dark
        self.assertEqual((good, "a white one reaches 4.2:1" in bad, "a dark one reaches 4.0:1" in bad), (None, True, True))
        both = plain("#101010")     # dark at the left, and bright where the smallest screen has its icons when the picture is centred
        ImageDraw.Draw(both).rectangle((700, 300, 1100, 1000), fill="#F0F0F0")
        good, bad, _ = views.label(both)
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
        for x, y, where in ((60, 830, "under icon 5 in tiled-3840x2160"), (60, 860, None), (270, 50, None), (1500, 1000, None)):     # there, below and beside the cells of all views
            night = Image.new("RGB", SIZE, "#202020")
            patch(x, y)
            self.picture("dark", night)
            end, said = self.go("--check")
            self.assertEqual(end, int(bool(where)), (x, y, said))
            self.assertIn(where or "2 pictures measured", said)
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
        text = (self.root / "docs/quality.md").read_text()
        self.assertEqual(self.go("--write")[0], 0)
        now = json.loads((self.root / "manifest.json").read_bytes())
        self.assertEqual(now["pairs"][0].pop("labels"), self.LABELS)
        self.assertEqual(now, self.listed)
        there = (self.root / "docs/quality.md").read_text()
        self.assertIn(self.TABLE, there)
        around = lambda t: (t.partition("<!-- made:labels -->")[0], t.partition("<!-- /made:labels -->")[2])
        self.assertEqual(around(there), around(text))
        times = lambda: [(self.root / name).stat().st_mtime_ns for name in ("manifest.json", "docs/quality.md")]
        before, then = self.files(), times()
        self.assertEqual((self.go("--write")[0], self.files() == before, times()), (0, True, then))
        self.assertEqual(self.go("--check")[0], 0)

    def test_a_wrong_label_or_table_is_named_and_written_again(self):
        self.go("--write")
        both = [self.root / "manifest.json", self.root / "docs/quality.md"]
        right = [p.read_text() for p in both]
        patch = mock.patch.object(views, "measure", return_value=views.measure(json.loads(right[0]), self.root))     # the pictures stay the same here
        patch.start()
        self.addCleanup(patch.stop)

        def refused(said):
            self.assertEqual(self.go("--check"), (1, said))
            self.assertEqual(self.go("--write")[0], 0)
            self.assertEqual([p.read_text() for p in both], right)
        night = lambda **more: lambda pair: pair["labels"]["dark"].update(more)
        labels = lambda *faults: "".join(f"manifest.json: labels of {self.name}, {fault}: python3 tools/views.py --write\n" for fault in faults)
        light, dark = '{"colour": "#1B1B1B", "contrast": 13.0}', '{"colour": "#FFFFFF", "contrast": 16.2}'
        contrast = lambda here: (night(contrast=here), [f"dark contrast is {json.dumps(here)}, measured is 16.2"])
        table = "docs/quality.md: the table of the labels is not the measured one: python3 tools/views.py --write\n"
        for change, faults in ((night(colour="#1B1B1B"), ['dark colour is "#1B1B1B", measured is "#FFFFFF"']), contrast(16.1), contrast("16.2"), contrast(True), contrast(None), (night(colour=["#FFFFFF"]), ['dark colour is ["#FFFFFF"], measured is "#FFFFFF"']),
                               (night(more=1), ["dark more is 1, measured is missing"]), (night(more=None), ["dark more is null, measured is missing"]), (lambda pair: pair["labels"]["dark"].pop("contrast"), ["dark contrast is missing, measured is 16.2"]), (night(colour=0, contrast=5), ['dark colour is 0, measured is "#FFFFFF"', "dark contrast is 5, measured is 16.2"]),
                               (lambda pair: pair["labels"].update(noon=1), ["noon is 1, and there is no such light"]), (lambda pair: pair["labels"].pop("dark"), [f"dark is null, measured is {dark}"]),
                               (lambda pair: pair.pop("labels"), [f"light is null, measured is {light}", f"dark is null, measured is {dark}"]), (lambda pair: pair.update(labels=[]), [f"light is null, measured is {light}", f"dark is null, measured is {dark}"]),
                               (lambda pair: pair.update(labels={"light": 1, "dark": 2}), [f"light is 1, measured is {light}", f"dark is 2, measured is {dark}"])):
            listed = json.loads(right[0])
            change(listed["pairs"][0])
            self.save(listed)
            refused(labels(*faults))
        both[1].write_text(right[1].replace("16.2:1", "9.0:1"))     # what a run leaves that broke off between the two
        refused(table)
        self.save(listed)
        both[1].write_text(right[1].replace("16.2:1", "9.0:1"))
        refused(labels(*faults) + table)
        for old, new in (("<!-- /made:labels -->", ""), ("<!-- made:labels -->", "<!-- made:labels --> "), ("<!-- made:labels -->", "<!-- made:labels -->\n\n<!-- made:labels -->"), (None, None)):
            both[1].write_text(right[1].replace(old, new) if old else right[1].replace("<!-- made:", "<!-- x").replace("<!-- /made:", "<!-- made:").replace("<!-- x", "<!-- /made:"))     # last: the two changed over
            for word in ("--check", "--write"):
                end, said = self.go(word)
                self.assertEqual((end, "docs/quality.md has no place for the labels" in said), (2, True))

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
        with full("quality"):     # the manifest is there, the table is not
            end, said = self.go("--write")
        half = self.files()
        self.assertEqual((end, "No space left" in said, [k for k in half if half[k] != before.get(k)]), (2, True, ["manifest.json"]))
        end, said = self.go("--check")
        self.assertEqual((end, said.startswith("docs/quality.md: the table"), said.count("\n")), (1, True, 1))
        self.assertEqual((self.go("--write")[0], self.go("--check")[0]), (0, 0))

    def test_the_patch_of_a_repair_carries_both_files(self):
        """The real tools/drift.py and issue.py on a copy with one design, as drift.yml runs them."""
        for name in ("tools", "family.json"):
            (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name, **({"ignore": shutil.ignore_patterns("node_modules", "__pycache__")} if (ROOT / name).is_dir() else {}))
        family = json.loads((self.root / "family.json").read_text())
        family["rows"] = [r for r in family["rows"] if r["name"] == "labels"]
        (self.root / "family.json").write_text(json.dumps(family))
        self.go("--write")
        both = [self.root / "manifest.json", self.root / "docs/quality.md"]
        right = [p.read_bytes() for p in both]
        self.picture("dark", Image.new("RGB", SIZE, "#303030"))     # a new picture and its digest; the labels are the ones of the old picture
        old = [p.read_bytes() for p in both]
        # tools/drift.py writes over a file only as git here has it
        for words in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "all"]):
            subprocess.run(["git", *words], cwd=self.root, check=True)

        def look(*words):
            done = subprocess.run([sys.executable, "-B", "tools/drift.py", "--report", "report", *words], cwd=self.root, capture_output=True, text=True)
            return done.returncode, json.loads((self.root / "report").read_text())[0]["state"]
        self.assertEqual(look(), (1, "changed"))
        self.assertEqual(look("--repair")[0], 0)
        git = lambda *words, **how: subprocess.run(["git", *words], cwd=self.root, capture_output=True, check=True, **how).stdout
        (self.root / "paths").write_bytes(subprocess.run([sys.executable, "-B", "tools/common/issue.py", "--repaired", "report"], cwd=self.root, capture_output=True, check=True).stdout)
        git("add", "--pathspec-from-file=paths")
        patch = git("diff", "--cached", "--binary")
        git("reset", "-q", "--hard")
        self.assertEqual([p.read_bytes() for p in both], old)
        git("apply", "--cached", input=patch)
        subprocess.run([sys.executable, "-B", "tools/common/repairs.py"], cwd=self.root, input=git("diff", "--cached", "--raw", "-z", "--no-renames"), capture_output=True, check=True)
        git("-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "repair")
        git("reset", "-q", "--hard")
        self.assertEqual(look(), (0, "in step"))
        self.assertTrue(all(p.read_bytes() != was for p, was in zip(both, right)))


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

    def test_the_place_of_each_fault_is_cut_out(self):
        """Each cut has the fault inside: found there again, at the pixel that the name of the file says."""
        sound = original("silk-light")
        pixels = numpy.asarray(sound).astype(int)
        seam, steps = pixels.copy(), pixels.copy()
        seam[:, 1300:] -= 4
        steps[200:700, 1900:2200] = (200 + numpy.arange(300) // 30 * 5)[None, :, None]
        grid, small = pixels.copy(), BytesIO()
        Image.fromarray(pixels[800:1200, 400:800].astype("uint8")).save(small, "JPEG", quality=4)
        grid[800:1200, 400:800] = numpy.asarray(Image.open(small))
        patch = numpy.full((1440, 2560, 3), 32)
        patch[300:312, 60:72] = 255
        for what, made, box in (("seam", seam, (1300, 0, 1301, 1440)), ("steps", steps, (1900, 200, 2200, 700)), ("blocks", grid, (400, 800, 800, 1200)), ("white-label", patch, None)):
            image = Image.fromarray(made.clip(0, 255).astype("uint8"))
            self.picture("light", image)
            folder = f"build/{what}"
            with mock.patch.dict(views.LIMITS, {"blocks": 1.2 if what == "blocks" else 1.8}):     # one corner of a large picture is not much of all its jumps
                words = ("--check",) if box is None else ("--surface",) if what == "seam" else ("--surface", f"wallpapers/{self.name}-light.jpg")
                end, said = self.go(*words, "--faults", folder)
            self.assertEqual(end, 1, said)
            files = sorted((self.root / folder).iterdir())
            self.assertIn(f"{len(files)} places in {folder}\n", said)
            mine = [f for f in files if f"-{what}-" in f.name]
            self.assertEqual(len(mine), 1, [f.name for f in files])
            before, x, y = mine[0].stem.rsplit("-", 2)
            x, y, cut = int(x), int(y), Image.open(BytesIO(mine[0].read_bytes()))
            self.assertEqual(cut.size, (256, 256))
            self.assertIn(f"{self.name}-light-", before)
            if box is None:     # the patch in the view that the name says, and white in the middle of the cut or where the edge of the screen puts it
                self.assertEqual(cut.getextrema()[0][1], 255)
                self.assertRegex(said, rf"a white one reaches [\d.]+:1 at {x}, {y} under icon \d in {before.partition('-light-')[2].removesuffix('-white-label')}")
                continue
            self.assertTrue(box[0] - 16 <= x <= box[2] + 16 and box[1] - 16 <= y <= box[3] + 16, (what, x, y))     # half a cell
            left, top = min(max(0, x - 128), 2560 - 256), min(max(0, y - 128), 1440 - 256)
            shown = cuts.picture(self.root / f"wallpapers/{self.name}-light.jpg", "it").crop((left, top, left + 256, top + 256))
            self.assertEqual(cut.tobytes(), shown.tobytes(), what)

    def test_places_go_into_a_new_folder_and_only_when_there_is_a_fault(self):
        self.assertEqual(self.go("--surface", "--faults", "build/none"), (0, "2 surfaces are sound\n"))
        self.assertFalse((self.root / "build").exists())
        (self.root / "build/old").mkdir(parents=True)
        for folder in ("build/old", "elsewhere", "../build/x", "/tmp/x"):
            with mock.patch.object(views, "surface", side_effect=AssertionError("measured first")):
                end, said = self.go("--surface", "--faults", folder)
            self.assertEqual(end, 2, folder)
            self.assertRegex(said, "^refused: .*(exists already|is not a file of build/)")
        for words in (("--write",), ("--out", "build/x")):
            with self.assertRaises(SystemExit):
                self.go(*words, "--faults", "build/y")
        self.assertEqual([p.name for p in (self.root / "build").iterdir()], ["old"])
        few = Image.new("L", (256, 1)).resize(SIZE)
        few.putdata([x // 100 * 10 for x in range(2560)] * 1440)
        self.picture("dark", few.convert("RGB"))     # steps, a seam at each, and a jump on the 8-pixel grid
        before = self.files()
        for call in ("save", "rename"):     # a disk that refuses the second file, and the last move
            real, asked = getattr(Image.Image if call == "save" else Path, call), []

            def refuse(*words, **more):
                asked.append(1)
                if len(asked) == (2 if call == "save" else 1):
                    raise OSError(28, "No space left on device")
                return real(*words, **more)
            with mock.patch.object(Image.Image if call == "save" else Path, call, refuse):
                end, said = self.go("--surface", "--faults", "build/deep/all")
            self.assertEqual((end, "No space left" in said, self.files() == before, (self.root / "build/deep").exists()), (2, True, True, False), said)
        end, said = self.go("--surface", "--faults", "build/deep/all")
        names = sorted(p.name for p in (self.root / "build/deep/all").iterdir())
        self.assertEqual((end, len(names), "3 places in build/deep/all" in said), (1, 3, True), said)
        self.assertEqual([n.split("-")[3] for n in names], ["blocks", "seam", "steps"])
        for path in ("samples/a-b.jpg", "samples-a/b.jpg"):     # each file has cuts of its own
            (self.root / path).parent.mkdir()
            shutil.copy(self.root / f"wallpapers/{self.name}-dark.jpg", self.root / path)
        self.assertIn("6 places in build/two", self.go("--surface", "samples/a-b.jpg", "samples-a/b.jpg", "--faults", "build/two")[1])
        Image.new("RGB", (8, 8)).save(self.root / "samples/small.jpg")
        self.assertEqual(self.go("--surface", "samples/small.jpg", "--faults", "build/small")[0], 1)     # too small to have a place

    def test_what_a_killed_run_left_does_not_stop_the_next(self):
        few = Image.new("RGB", (8, 8))
        for path in ("build/.staging/old/half.png", "build/mine/one.png"):
            (self.root / path).parent.mkdir(parents=True)
            (self.root / path).touch()
        with views.folder(self.root, "build/new") as made:
            self.assertEqual((made, list(made.iterdir())), (self.root / "build/.staging", []))
            few.save(made / "one.png")
            self.assertFalse((self.root / "build/new").exists())
        self.assertEqual(sorted(str(p.relative_to(self.root / "build")) for p in (self.root / "build").rglob("*")), ["mine", "mine/one.png", "new", "new/one.png"])

    def test_a_run_that_is_killed_anywhere_costs_one_more_run(self):
        """Killed at each call that changes the disk, also while it cleans up after a full disk; the next run ends well."""
        class Killed(BaseException):
            pass
        build, few = self.root / "build", Image.new("RGB", (8, 8))
        (build / "mine").mkdir(parents=True)
        (build / "mine/one.png").touch()

        def run(at, full=False):
            left = [at]

            def dying(real):
                def call(*words, **more):
                    left[0] -= 1
                    if left[0] <= 0:     # nor does anything after it happen
                        raise Killed
                    return real(*words, **more)
                return call
            with ExitStack() as patched:
                for name in ("mkdir", "unlink", "rmdir", "rename"):
                    patched.enter_context(mock.patch.object(os, name, dying(getattr(os, name))))
                patched.enter_context(mock.patch.object(Image.Image, "save", dying(Image.Image.save)))
                try:
                    with views.folder(self.root, "build/new") as made:
                        few.save(made / "one.png")
                        if full:
                            raise OSError(28, "No space left on device")
                        few.save(made / "two.png")
                    return "whole"
                except Killed:
                    return "killed"
                except OSError:
                    return "full"
        for full, end in ((False, "whole"), (True, "full")):
            for at in range(1, 40):
                ended = run(at, full)
                if (build / "new").exists():     # it is there whole or not at all
                    self.assertEqual(ended, "whole")
                else:
                    self.assertEqual(run(99), "whole", (full, at))
                self.assertEqual(sorted(str(p.relative_to(build)) for p in build.rglob("*")), ["mine", "mine/one.png", "new", "new/one.png", "new/two.png"], (full, at))
                shutil.rmtree(build / "new")
                if ended == end:
                    break
            self.assertEqual(ended, end)
            self.assertGreater(at, 4)

    def test_a_place_that_cannot_be_used_is_refused_by_name(self):
        (self.root / "build").mkdir()
        for place in ("build", "build/.staging", "build/.staging/deep"):
            self.assertEqual(self.go("--out", place), (2, f"refused: {place} is this tool's own place; name a folder under build/\n"))
        (self.root / "build").rmdir()
        self.assertEqual(self.go("--out", "build")[0], 2)
        (self.root / "store").mkdir()
        (self.root / "build").symlink_to(self.root / "store")
        for words in (("--out", "build/new"), ("--surface", "--faults", "build/new")):
            self.assertEqual(self.go(*words), (2, "refused: build/ is a link or another disk: make it a plain folder\n"))
        self.assertEqual(list((self.root / "store").iterdir()), [])
        (self.root / "build").unlink()
        (self.root / "build").mkdir()
        real = Path.stat
        with mock.patch.object(Path, "stat", lambda path, **more: mock.Mock(wraps=real(path, **more), st_dev=1, st_mode=real(path, **more).st_mode) if path.name == "build" else real(path, **more)):
            self.assertIn("build/ is a link or another disk", self.go("--out", "build/new")[1])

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
            for words in (("--check",), ("--write",), ("--surface",), ("--out", "build/views"), ("--surface", f"wallpapers/{self.name}-light.jpg", f"wallpapers/{self.name}-dark.jpg")):
                end, said = self.go(*words)
                self.assertEqual((end, self.files() == before), (2, True), (what, words))
                self.assertRegex(said, f"^refused: wallpapers/{self.name}-dark.jpg {what}")
            self.assertFalse((self.root / "build").exists())
        for size in ((8192, 16), (16, 8192)):
            place.write_bytes(wide(*size))
            self.assertEqual(cuts.picture(place, "large").size, size)
        for size in ((8193, 8), (8, 8193)):
            place.write_bytes(wide(*size))
            with mock.patch.object(Image.Image, "convert", side_effect=AssertionError("decoded")):
                self.assertRaisesRegex(Refused, "more than 8192", cuts.picture, place, "huge")

    def test_the_surface_alone_draws_no_view(self):
        with mock.patch.object(views, "views", side_effect=AssertionError("drawn")):
            self.assertEqual(self.go("--surface"), (0, "2 surfaces are sound\n"))

    def test_the_smallest_picture_that_is_measured(self):
        for size, what in (((32, 32), None), ((32, 900), None), ((900, 32), None), ((31, 900), "is 31 x 900, too small"), ((900, 31), "is 900 x 31, too small"), ((1, 1), "is 1 x 1, too small")):
            Image.new("RGB", size, "#808080").save(self.root / "wallpapers/strip.jpg")
            end, said = self.go("--surface", "wallpapers/strip.jpg")
            self.assertEqual(end, int(bool(what)), size)
            self.assertIn(f"wallpapers/strip.jpg {what}" if what else "1 surfaces are sound", said)

    def test_an_original_that_is_too_small_is_refused_by_every_command(self):
        for size in ((8192, 1), (2559, 1440), (2560, 1439)):
            self.picture("dark", Image.new("RGB", size, "#202020"))
            before = self.files()
            for words in (("--check",), ("--write",), ("--surface",), ("--out", "build/views")):
                self.assertEqual(self.go(*words), (2, f"refused: wallpapers/{self.name}-dark.jpg is {size[0]} x {size[1]}, and an original has 2560 x 1440 at least\n"), words)
            self.assertEqual(self.files(), before)
        self.picture("dark", Image.new("RGB", (2560, 1500), "#202020"))
        self.assertIn("is 2560 x 1500, not of the shape of 2560 x 1440", self.go("--surface")[1])
        self.picture("dark", Image.new("RGB", SIZE, "#202020"))
        listed = json.loads((self.root / "manifest.json").read_bytes())
        for size in ([3840, 2160], [2560.0, 1440.0], 2560, None):
            listed["pairs"][0]["dark"]["master"]["size"] = size
            self.save(listed)
            for words in (("--check",), ("--out", "build/views"), ("--surface", f"wallpapers/{self.name}-dark.jpg")):
                self.assertEqual(self.go(*words), (2, f"refused: wallpapers/{self.name}-dark.jpg {'is 2560 x 1440, and the manifest says [3840, 2160]' if size == [3840, 2160] else 'has no size'}: python3 tools/cuts.py --write\n"))

    def test_who_waits_sees_each_picture(self):
        class Terminal(StringIO):
            isatty = lambda _: True
        with mock.patch.object(sys, "argv", ["views.py", "--surface"]), redirect_stderr(Terminal()) as said, redirect_stdout(StringIO()):
            self.assertEqual(views.main(), 0)
        self.assertEqual(said.getvalue(), f"1 of 2: {self.name}-light\n2 of 2: {self.name}-dark\n")
        for words in (("init", "-q"), ("add", "-A"), ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "kept")):
            subprocess.run(["git", *words], cwd=self.root, check=True)
        with mock.patch.object(sys, "argv", ["views.py", "--same"]), redirect_stderr(Terminal()) as said, redirect_stdout(StringIO()):
            self.assertEqual(views.main(), 0)
        self.assertEqual(sorted(line.partition(": ")[2] for line in said.getvalue().splitlines()), [f"wallpapers/{self.name}-{mode}.jpg: 0 apart, as large as before" for mode in ("dark", "light")])
        self.assertEqual([line[:6] for line in said.getvalue().splitlines()], ["1 of 2", "2 of 2"])
        real, second, told = views.original, threading.Event(), Terminal()

        def slow(listed, root, name, mode, kind="master"):     # the first one waits until the second was told
            if mode == "light":
                self.assertTrue(second.wait(60), "the second was not told while the first was at work")
            return real(listed, root, name, mode, kind)
        told.write = lambda words: (StringIO.write(told, words), "-dark.jpg" in words and second.set())[0]
        with mock.patch.object(sys, "argv", ["views.py", "--same"]), mock.patch.object(views, "original", slow), redirect_stderr(told), redirect_stdout(StringIO()):
            self.assertEqual(views.main(), 0)
        self.assertRegex(told.getvalue(), rf"^1 of 2: wallpapers/{self.name}-dark.jpg")

    def test_a_file_is_named_inside_this_folder(self):
        for path in ("../picture.jpg", "/etc/hostname", "wallpapers/../../x.jpg"):
            end, said = self.go("--surface", path)
            self.assertEqual((end, said), (2, f"refused: {path!r} is not a file of ./\n"))
        self.assertEqual(self.go("--surface", "wallpapers/nobody.jpg")[0], 2)


class Same(Folder):
    """A new original against the one that a commit holds."""
    def setUp(self):
        super().setUp()
        self.old = original("silk-dark").resize(SIZE)
        self.picture("light", self.old)
        self.git("init", "-q")
        self.keep()

    def git(self, *words):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *words], cwd=self.root, check=True, capture_output=True)

    def keep(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "kept")

    def test_another_picture_is_named_with_value_limit_and_place(self):
        moved = self.old.copy()
        moved.paste(self.old.crop((1400, 640, 1700, 940)), (1408, 648))
        for what, image, box in (("mirrored", self.old.transpose(Image.Transpose.FLIP_LEFT_RIGHT), None), ("moved", moved, (1400, 640, 1708, 948)), ("another design", original("vesper-dark"), None)):
            self.picture("light", image.resize((3840, 2160), Image.Resampling.BICUBIC))
            end, said = self.go("--same")
            self.assertEqual(end, 1, what)
            found = [*re.finditer(rf"(?m)^wallpapers/{self.name}-light.jpg is another picture than in HEAD: ([\d.]+) apart at (\d+), (\d+), the limit is {views.APART}$", said)]
            self.assertEqual(len(found), 1, said)
            self.assertGreater(float(found[0][1]), 3 * views.APART, what)
            x, y = (int(found[0][n]) / 1.5 for n in (2, 3))
            if box:
                self.assertTrue(box[0] - 16 <= x <= box[2] + 16 and box[1] - 16 <= y <= box[3] + 16, (x, y))
            self.assertIn(f"wallpapers/{self.name}-dark.jpg: 0 apart, as large as before", said)
        self.picture("light", moved)
        end, said = self.go("--same", "--faults", "build/same")
        self.assertEqual((end, "3 places in build/same" in said), (1, True), said)
        place = re.search(r"apart at (\d+), (\d+)", said)
        x, y = int(place[1]), int(place[2])
        new, old, seen = (Image.open(BytesIO((self.root / f"build/same/{self.name}-light-{what}-{x}-{y}.png").read_bytes())) for what in ("new", "old", "difference"))
        box = (x - 128, y - 128, x + 128, y + 128)
        kept = lambda path: cuts.picture(BytesIO(path) if isinstance(path, bytes) else path, "it").crop(box).tobytes()
        self.assertEqual(new.tobytes(), kept(self.root / f"wallpapers/{self.name}-light.jpg"))
        self.assertEqual(old.tobytes(), kept(subprocess.run(["git", "show", f"HEAD:wallpapers/{self.name}-light.jpg"], cwd=self.root, capture_output=True, check=True).stdout))
        self.assertGreater(max(high for _, high in seen.getextrema()), 100)

    def test_an_enlarged_file_passes_and_has_no_detail(self):
        larger = self.old.resize((3840, 2160), Image.Resampling.BICUBIC)
        self.picture("light", larger)
        end, said = self.go("--same", "HEAD")
        self.assertEqual(end, 0, said)
        self.assertRegex(said, rf"wallpapers/{self.name}-light.jpg: [\d.]+ apart, no more detail than an enlarged file\n")
        pixels = numpy.asarray(larger).astype(int)
        pixels[600:1100, 1500:2300] += (numpy.indices((500, 800)).sum(0) % 2 * 12 - 6)[..., None]     # finer than the old size can hold
        self.picture("light", Image.fromarray(pixels.clip(0, 255).astype("uint8")))
        end, said = self.go("--same", "HEAD")
        self.assertEqual(end, 0, said)
        times = re.search(r"light.jpg: [\d.]+ apart, ([\d.]+) times the detail of an enlarged file\n", said)
        self.assertGreater(float(times[1]), 3)

    def test_what_cannot_be_compared(self):
        self.assertEqual(self.go("--same", "nobody"), (2, "refused: 'nobody' is no commit of this repository\n"))
        self.assertEqual(self.go("--same=--all")[0], 2)
        self.picture("dark", Image.new("RGB", (4000, 1500), "#202020"))
        self.keep()
        self.picture("dark", Image.new("RGB", SIZE, "#202020"))
        self.assertIn(f"wallpapers/{self.name}-dark.jpg is 2560 x 1440, and 4000 x 1500 in HEAD\n", self.go("--same")[1])
        self.keep()
        whole = (self.root / f"wallpapers/{self.name}-dark.jpg").read_bytes()
        self.git("rm", "-q", "--cached", f"wallpapers/{self.name}-dark.jpg")
        self.git("commit", "-qm", "without")
        self.assertEqual(self.go("--same"), (0, f"wallpapers/{self.name}-light.jpg: 0 apart, as large as before\nwallpapers/{self.name}-dark.jpg: not in HEAD, so there is nothing to compare\n"))
        self.picture("dark", whole[:len(whole) // 2])
        (self.root / "wallpapers/gone-dark.jpg").write_bytes(whole)
        self.keep()
        (self.root / "wallpapers/gone-dark.jpg").unlink()
        self.picture("dark", whole)
        end, said = self.go("--same")
        self.assertEqual((end, "of HEAD is no whole JPEG" in said), (2, True), said)
        (self.root / "wallpapers/gone-dark.jpg").write_bytes(whole)
        self.keep()
        (self.root / "wallpapers/gone-dark.jpg").unlink()
        end, said = self.go("--same")
        self.assertEqual((end, "wallpapers/gone-dark.jpg is in HEAD, and not here\n" in said), (1, True), said)
        right = (self.root / "manifest.json").read_bytes()
        for content, what in ((right.replace(digest(whole).encode(), b"0" * 64), f"wallpapers/{self.name}-dark.jpg of HEAD differs from the manifest of that commit"), (b"{}", "manifest.json of HEAD is not one of these pictures")):
            (self.root / "manifest.json").write_bytes(content)
            self.keep()
            (self.root / "manifest.json").write_bytes(right)
            end, said = self.go("--same")
            self.assertEqual((end, what in said), (2, True), said)

    def test_a_tree_that_git_cannot_read_is_no_agreement(self):
        real = subprocess.run
        for word in ("ls-tree", "show"):
            broken = lambda words, **more: subprocess.CompletedProcess(words, 128, b"", b"fatal: bad object") if words[1] == word else real(words, **more)
            with mock.patch.object(views.subprocess, "run", broken):
                self.assertEqual(self.go("--same"), (2, "refused: HEAD cannot be read: fatal: bad object\n"))

    def test_a_plain_picture_and_the_last_rows_are_compared_too(self):
        self.picture("dark", Image.new("RGB", (3840, 2160), "#202020"))
        self.assertIn(f"{self.name}-dark.jpg: 0 apart, no more detail than an enlarged file", self.go("--same")[1])
        grey = Image.new("RGB", (3200, 1800), "#808080")
        self.picture("dark", grey)
        self.keep()
        grey.paste("#FFFFFF", (0, 1792, 3200, 1800))
        self.picture("dark", grey)
        end, said = self.go("--same")
        self.assertEqual((end, "dark.jpg is another picture" in said and ", 1799," in said), (1, True), said)


if __name__ == "__main__":
    unittest.main()
