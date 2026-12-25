import json
import re
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest import mock

import numpy
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cuts
import drawing
import views
from draw import paint

SAME = .5     # measured: a committed file has .69 of the grain, the same one enlarged from half its size .31, and one moved by a pixel .10
NEAR = 2.2     # measured: a committed file is 1.7 levels away, and one whose shapes stand a pixel beside their place 2.6 at least
PAIRS = {pair["id"]: pair for pair in json.loads((ROOT / "manifest.json").read_bytes())["pairs"]}


def committed(name):
    """The file in wallpapers/ that has this name in an archive."""
    paths = [path for pair in PAIRS.values() for mode in ("light", "dark") for path in cuts.originals(pair, mode).values()]
    return Image.open(ROOT / next(path for path in paths if cuts.title(path) == name)).convert("RGB")


def grain(picture):
    grey = picture.convert("L")
    return numpy.asarray(grey, numpy.float32) - numpy.asarray(grey.filter(ImageFilter.BoxBlur(2)), numpy.float32)


def alike(one, other):
    """How far two pictures have the same grain: 1 the same, 0 none of it. A hard edge is no grain, and any copy has it at the same place."""
    a, b = grain(one), grain(other)
    calm = (abs(a) < 8) & (abs(b) < 8)
    a, b = a[calm], b[calm]
    return float((a * b).sum() / numpy.sqrt((a * a).sum() * (b * b).sum()))


def away(one, other):
    """How far two pictures are from each other at the worst place, in levels, without their grain: means of 7 by 7 pixels."""
    apart = numpy.asarray(one, numpy.float32) - numpy.asarray(other, numpy.float32)
    for way in (0, 1):
        run = numpy.cumsum(numpy.pad(apart, [(1, 0) if way == n else (0, 0) for n in (0, 1, 2)]), way, numpy.float64)
        apart = (run[7:] - run[:-7] if way == 0 else run[:, 7:] - run[:, :-7]) / 7
    return float(numpy.abs(apart).max())


def edges(picture):
    """Where a picture changes most."""
    grey = numpy.asarray(picture.convert("L").resize((picture.width // 12, picture.height // 12), Image.Resampling.BOX), float)
    much = numpy.hypot(*numpy.gradient(grey))
    return much > numpy.percentile(much, 90)


class Measures(unittest.TestCase):
    def test_one_changed_row_at_the_edge_is_seen(self):
        black = Image.new("RGB", (8, 8))
        for box in ((0, 0, 8, 1), (0, 7, 8, 8), (0, 0, 1, 8), (7, 0, 8, 8)):
            other = black.copy()
            other.paste((255, 255, 255), box)
            self.assertAlmostEqual(away(black, other), 255 / 7, 3, box)

    def test_hard_edges_do_not_pass_for_grain(self):
        shape = numpy.kron(numpy.indices((12, 12)).sum(0) % 2, numpy.ones((25, 25))) * 90 + 80
        one, two = (Image.fromarray((shape + numpy.random.default_rng(seed).normal(0, 1.2, shape.shape)).round().astype("uint8")).convert("RGB") for seed in (1, 2))
        self.assertGreater(alike(one, one), .99)
        self.assertLess(alike(one, two), .1)


class Drawn:
    """What holds for every design that a program draws. Each has a class of its own below, so that each can run alone."""
    design = None

    def test_the_program_draws_the_committed_files_and_no_others(self):
        """At their own size. The grain says that the file comes from the program, and the rest that the program still draws the same."""
        names = []
        for name, values in drawing.drawn(self.design):
            names.append(name)
            drawn, there = paint.picture(values), committed(name)
            self.assertEqual(there.size, drawn.size, name)
            self.assertGreater(alike(drawn, there), SAME, name)
            self.assertLess(away(drawn, there), NEAR, name)
            for way in (0, 1):     # the shapes move, and the grain stays
                self.assertGreater(away(paint.picture(numpy.roll(values, 1, way)), there), NEAR, (name, way))
            enlarged = there.resize((there.width // 2, there.height // 2), Image.Resampling.BOX).resize(there.size, Image.Resampling.LANCZOS)
            moved = there.transform(there.size, Image.Transform.AFFINE, (1, 0, 1, 0, 1, 0))
            other = committed("silk-dark.jpg").resize(there.size)
            darker = committed(name.replace("-dark", "-light") if "-dark" in name else name.replace("-light", "-dark")).point(lambda v: v // 3)
            for what, wrong in (("the other light made darker", darker), ("enlarged", enlarged), ("moved by a pixel", moved), ("another picture", other)):
                self.assertLess(alike(drawn, wrong), SAME, (name, what))
        self.assertCountEqual(names, [f"{self.design}-{end}.jpg" for end in ("dark", "dark-phone", "light", "light-phone")])

    def test_no_cut_shows_the_squares_of_a_jpeg(self):
        for mode in ("light", "dark"):
            for name in PAIRS[self.design][mode].keys() - {"master", "phone", "640"}:
                path = PAIRS[self.design][mode][name]["path"]
                self.assertLess(views.surface(Image.open(ROOT / path).convert("RGB"))["blocks"][0], views.LIMITS["blocks"], path)

    def test_day_and_night_are_one_place_and_two_pictures(self):
        for kind in drawing.SIZES:
            day, night = (committed(f"{self.design}-{mode}{kind}.jpg") for mode in ("light", "dark"))
            self.assertGreater((edges(day) & edges(night)).sum() / edges(day).sum(), .5, (self.design, kind))     # by chance it is 0.1
            # In its own place it fits best, and not a little beside it.
            near, far = edges(day)[2:-2, 2:-2], edges(night)
            fits = {(down, across): (near & numpy.roll(far, (down, across), (0, 1))[2:-2, 2:-2]).sum() for down in (-1, 0, 1) for across in (-1, 0, 1)}
            self.assertGreater(fits.pop((0, 0)), max(fits.values()), (self.design, kind, fits))
            # The day made darker keeps the order of light and dark everywhere. A night of its own does not.
            a, b = (numpy.asarray(p.convert("L").resize((64, 64)), float).ravel() for p in (day, night))
            self.assertLess(numpy.corrcoef(a, b)[0, 1], .9, (self.design, kind))


    def inside(self, heart, room=.15):
        """The place that makes the design, (left, top) of a wide or a tall picture from 0 to 1, is in every cut and on every phone, with room around it."""
        listed = json.loads((ROOT / "manifest.json").read_bytes())
        shown = [("", tuple(about["size"]), PAIRS[self.design]["focus"]) for about in listed["cuts"].values()] + [("-phone", phone, (50, 50)) for phone in views.PHONES]
        for kind, screen, focus in shown:
            size, (x, y) = drawing.SIZES[kind], heart(*drawing.SIZES[kind])
            left, top, right, bottom = cuts.box(size, screen, focus)
            for at in ((x * size[0] - left) / (right - left), (y * size[1] - top) / (bottom - top)):
                if not room < at < 1 - room:
                    return f"{kind or 'wide'} at {screen}: {at:.2f}"


class Aurora(Drawn, unittest.TestCase):
    design = "aurora"


class Origami(Drawn, unittest.TestCase):
    design = "origami"

    def test_the_folds_meet_in_every_cut_and_on_every_phone(self):
        from draw import origami

        def meet(wide, high):     # where the two strongest folds cross
            (ax, ay, a, _), (bx, by, b, _) = (origami.TALL if high > wide else origami.WIDE)[:2]
            ways = numpy.array([[numpy.cos(numpy.radians(v)), numpy.sin(numpy.radians(v))] for v in (a, b)])
            far = numpy.linalg.solve(numpy.stack([ways[0], -ways[1]], 1), [bx - ax, by - ay])[0]
            return (ax + far * ways[0][0]) * high / wide + .5, ay + far * ways[0][1] + .5
        self.assertIsNone(self.inside(meet))
        # Places that the whole picture shows well, and that one cut loses.
        self.assertRegex(self.inside(lambda wide, high: (.23, .5)), r"wide at \(1920, 1440\)")
        self.assertRegex(self.inside(lambda wide, high: (.5, .17)), r"-phone at \(1080, 1920\)")


class Lumen(Drawn, unittest.TestCase):
    design = "lumen"

    def test_it_is_the_logo_of_the_family(self):
        """tests/logo.svg is the file of Impossible Brand. Its four ribbons divide the square of the logo, so they also say which one goes over which."""
        from draw import lumen
        ribbons = re.findall(r'<path d="([^"]+)" fill="url\(#logo-[trbl]\)"', (ROOT / "tests/logo.svg").read_text())
        self.assertEqual(ribbons, [drawing for drawing, *_ in lumen.RIBBONS.values()])
        shape = Image.new("L", (368, 368))
        for number, drawing in enumerate(ribbons, 1):
            ImageDraw.Draw(shape).polygon(lumen.outline(drawing), fill=number)
        shape = numpy.array(shape)
        top, left = shape[96, 96], shape[272, 96]
        crossed, short = shape.copy(), shape.copy()
        crossed[240:304, 64:128], short[200:240, 64:128] = top, 0     # at the lower left, where the left ribbon goes over the top one
        self.assertNotEqual(top, left)

        def far(values, shape):
            """How far the colours are from one colour for each ribbon and one for the ground."""
            return sum(((values[shape == n] - values[shape == n].mean(0)) ** 2).sum() for n in range(5))
        for name in (f"lumen-{mode}{kind}.jpg" for kind in ("", "-phone") for mode in ("light", "dark")):
            there = committed(name)
            size, middle, high, _ = lumen.place(*there.size)
            values = numpy.asarray(there.resize((368, 368), Image.Resampling.BOX, box=(middle - size / 2, high - size / 2, middle + size / 2, high + size / 2)), float)
            for what, wrong in (("crosses the other way", crossed), ("a ribbon is cut short", short), ("seen in a mirror", shape[:, ::-1]), ("moved", numpy.roll(shape, 4, 1))):
                self.assertGreater(far(values, wrong), far(values, shape), (name, what))

    def corners(self, aside=0, down=0):
        """What ends the logo at the four sides, as places in a picture. Moved aside or down by a part of the picture, it is a logo that stands elsewhere."""
        from draw import lumen
        points = numpy.array([point for drawing, *_ in lumen.RIBBONS.values() for point in lumen.outline(drawing)])

        def at(index):
            def heart(wide, high):
                size, middle, top, _ = lumen.place(wide, high)
                x, y = points[index] / 368 - .5
                return (middle + x * size) / wide + aside, (top + y * size) / high + down
            return heart
        return [at(i) for i in (*points.argmin(0), *points.argmax(0))]

    def test_the_whole_logo_is_in_every_cut_and_on_every_phone(self):
        self.assertEqual([self.inside(corner, .05) for corner in self.corners()], [None] * 4)
        # Logos that the whole picture shows well, and that a cut or a phone cuts off.
        self.assertRegex(self.inside(self.corners(aside=-.35)[0], .05), r"wide at \(1920, 1440\)")
        self.assertRegex(self.inside(self.corners(down=.2)[3], .05), r"-phone at \(1080, 1920\)")


class Every(unittest.TestCase):
    def test_each_program_has_its_class(self):
        self.assertEqual({one.design for one in Drawn.__subclasses__()}, set(drawing.DESIGNS))


class Command(unittest.TestCase):
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.place = Path(place.name)
        small = mock.patch.object(drawing, "SIZES", {"": (160, 90), "-phone": (90, 195)})
        small.start()
        self.addCleanup(small.stop)

    def go(self, *words):
        with mock.patch.object(sys, "argv", ["drawing.py", *map(str, words)]), mock.patch("sys.stdout"), mock.patch("sys.stderr") as said:
            try:
                end = drawing.main()
            except SystemExit as stop:
                end = stop.code
        return end, "".join(call.args[0] for call in said.write.call_args_list)

    def test_four_files_or_none(self):
        for design in drawing.DESIGNS:
            with self.subTest(design):
                self.four_or_none(design)

    def four_or_none(self, design):
        out, real, saved = self.place / f"{design}/new", Image.Image.save, []

        def full(picture, path, **how):
            saved.append(path)
            if len(saved) == 3:
                raise OSError(28, "No space left on device")
            real(picture, path, **how)
        with mock.patch.object(Image.Image, "save", full):
            end, said = self.go(design, "--out", out)
        self.assertEqual((end, "No space left on device" in said, list(out.parent.iterdir())), (1, True, []))
        self.assertEqual(self.go(design, "--out", out), (0, ""))
        files = {p.name: p.read_bytes() for p in out.iterdir()}
        self.assertEqual(sorted(files), [f"{design}-{end}.jpg" for end in ("dark-phone", "dark", "light-phone", "light")])
        self.assertEqual({name: Image.open(BytesIO(data)).size for name, data in files.items()}, {f"{design}-{mode}{kind}.jpg": size for kind, size in drawing.SIZES.items() for mode in ("light", "dark")})
        end, said = self.go(design, "--out", out)
        self.assertEqual((end, "exists already" in said), (1, True))
        self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, files)

    def test_what_it_does_not_do(self):
        for design in drawing.DESIGNS:
            end, said = self.go(design, "--out", ROOT / "wallpapers/new")
            self.assertEqual((end, "lies in wallpapers/" in said, (ROOT / "wallpapers/new").exists()), (1, True, False), design)
        (self.place / "disk").mkdir()
        (self.place / "wallpapers").symlink_to(self.place / "disk")     # the pictures of a checkout on another disk
        with mock.patch.object(drawing, "ROOT", self.place):
            end, said = self.go("aurora", "--out", self.place / "wallpapers/new")
        self.assertEqual((end, "lies in wallpapers/" in said, list((self.place / "disk").iterdir())), (1, True, []))
        self.assertEqual(self.go("silk", "--out", self.place / "silk")[0], 2)     # nothing here can draw it
        (self.place / "file").write_text("")
        end, said = self.go("aurora", "--out", self.place / "file/new")
        self.assertEqual((end, "Traceback" in said), (1, False))


if __name__ == "__main__":
    unittest.main()
