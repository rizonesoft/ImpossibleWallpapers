"""tools/packs.py: each system gets the two originals of one design, the right one for each light, and nothing else passes for it."""
import io
import json
import re
import struct
import sys
import tempfile
import unittest
import zipfile
from hashlib import sha256
from pathlib import Path

import numpy
import pillow_heif
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import packs  # noqa: E402
from common.shell import Refused  # noqa: E402

LISTED = json.loads((ROOT / "manifest.json").read_bytes())
SIZE = (320, 180)


def picture(seed, bright, size=SIZE):
    """A quiet picture with a slope and a little grain, as the real ones are."""
    x = numpy.linspace(0, 40, size[0])[None, :, None] + numpy.random.default_rng(seed).normal(0, 1, (size[1], size[0], 3))
    out = io.BytesIO()
    Image.fromarray((x + bright).clip(0, 255).astype("uint8")).save(out, "JPEG", quality=95)
    return out.getvalue()


PAIR, OTHER, SMALL = ({"light": picture(s, 190, z), "dark": picture(s + 1, 20, z)} for s, z in ((1, SIZE), (3, SIZE), (1, (160, 90))))
OTHER = {"light": picture(5, 150), "dark": picture(6, 60)}


def opened(cabinet):
    """{name: bytes} of a .cab, read by its own description and not by the code that wrote it."""
    word, _, size, _, at, _, minor, major, folders, count, flags, _, _ = struct.unpack_from("<4sIIIIIBBHHHHH", cabinet)
    assert (word, size, major, minor, folders, flags) == (b"MSCF", len(cabinet), 1, 3, 1, 0)
    where, blocks, packing = struct.unpack_from("<IHH", cabinet, 36)
    assert packing == 0
    whole = b""
    for _ in range(blocks):
        _, held, real = struct.unpack_from("<IHH", cabinet, where)
        assert held == real <= 32768
        whole, where = whole + cabinet[where + 8:where + 8 + held], where + 8 + held
    assert where == len(cabinet)
    files = {}
    for _ in range(count):
        length, start, folder = struct.unpack_from("<IIH", cabinet, at)
        end = cabinet.index(b"\0", at + 16)
        assert folder == 0
        files[cabinet[at + 16:end].decode("ascii")] = whole[start:start + length]
        at = end + 1
    assert sum(map(len, files.values())) == len(whole)
    return files


class Folder(unittest.TestCase):
    """A repository with two designs of small pictures."""
    def setUp(self):
        there = tempfile.TemporaryDirectory()
        self.addCleanup(there.cleanup)
        self.root = Path(there.name)
        for folder in ("wallpapers", "install"):
            (self.root / folder).mkdir()
        for name in ("LICENSE", "install/windows.ps1", "install/gnome.sh", "install/Use.cmd", "install/Remove.cmd", "install/Use.sh", "install/Remove.sh"):
            (self.root / name).write_bytes((ROOT / name).read_bytes())
        self.listed = {"pairs": []}
        for design, pair in (("silk", PAIR), ("two-words", OTHER)):
            for mode in packs.MODES:
                (self.root / f"wallpapers/{design}-{mode}.jpg").write_bytes(pair[mode])
            self.listed["pairs"].append({"id": design, "title": design.replace("-", " ").capitalize()} | {mode: {"master": {"path": f"wallpapers/{design}-{mode}.jpg"}} for mode in packs.MODES})

    def test_every_design_gets_every_pack_with_its_own_originals(self):
        made = packs.make(self.root, self.listed, "1.2.0")
        self.assertEqual(set(made), {f"impossible-wallpapers-{d}-{k}-1.2.0.{e}" for d in ("silk", "two-words") for k, e in (("windows", "zip"), ("mac", "heic"), ("gnome", "zip"))})
        self.assertTrue(all(packs.NAME.fullmatch(n) for n in made))
        self.assertEqual({packs.NAME.fullmatch(n)["design"] for n in made}, {"silk", "two-words"})
        for design, title, pair in (("silk", "Silk", PAIR), ("two-words", "Two words", OTHER)):
            held = {}
            for kind in ("windows", "gnome"):
                with zipfile.ZipFile(io.BytesIO(made[f"impossible-wallpapers-{design}-{kind}-1.2.0.zip"])) as archive:
                    held[kind] = {n: archive.read(n) for n in archive.namelist()}
                    self.assertEqual(len(held[kind]), len(archive.namelist()))
                both = {f"{design}-{m}.jpg": pair[m] for m in packs.MODES} | {"LICENSE.txt": (ROOT / "LICENSE").read_bytes(), "pictures.sha256": "".join(f"{sha256(pair[m]).hexdigest()}  {design}-{m}.jpg\n" for m in ("light", "dark")).encode()}
                self.assertEqual({n: held[kind].pop(n, None) for n in both}, both)
                self.assertIn(title, held[kind].pop("how.txt").decode("ascii").splitlines()[0])
            self.assertEqual(held["gnome"], {name: (ROOT / "install" / name).read_bytes() for name in ("gnome.sh", "Use.sh", "Remove.sh")})
            self.assertEqual(held["windows"].pop("windows.ps1"), (ROOT / "install/windows.ps1").read_bytes())
            for name in ("Use.cmd", "Remove.cmd"):
                self.assertEqual(held["windows"].pop(name), (ROOT / "install" / name).read_bytes().replace(b"\n", b"\r\n"))
            self.assertEqual(set(held["windows"]), {f"{design}-{m}.themepack" for m in packs.MODES})
            for mode in packs.MODES:
                files = opened(held["windows"][f"{design}-{mode}.themepack"])
                self.assertEqual(files.pop(f"DesktopBackground\\{design}-{mode}.jpg"), pair[mode])
                (name, text), = files.items()
                said = text.decode("ascii").split("\r\n")
                self.assertEqual(name, f"{design}-{mode}.theme")
                for line in (f"DisplayName={title}, {mode}", f"Wallpaper=DesktopBackground\\{design}-{mode}.jpg", f"SystemMode={mode.title()}", f"AppMode={mode.title()}", "MTSM=DABJDKT"):
                    self.assertIn(line, said)

    def test_a_file_that_was_made_before_is_looked_at_and_kept(self):
        made = packs.make(self.root, self.listed, "1.2.0")
        macs = {n: c for n, c in made.items() if n.endswith(".heic")}
        self.assertEqual(packs.make(self.root, self.listed, "1.2.0", macs), made)
        one, two = sorted(macs)
        self.assertRaisesRegex(Refused, f"{re.escape(one)} is not there", packs.make, self.root, self.listed, "1.2.0", {two: macs[two]})
        self.assertRaisesRegex(Refused, "levels away from the original", packs.make, self.root, self.listed, "1.2.0", {one: macs[two], two: macs[one]})


class Mac(unittest.TestCase):
    def test_a_wrong_file_is_named(self):
        good = packs.mac(PAIR)
        self.assertIsNone(packs.look(good, PAIR))
        twice = packs.mac({"light": PAIR["light"], "dark": PAIR["light"]})
        turned = packs.mac({"light": PAIR["dark"], "dark": PAIR["light"]})
        plain = io.BytesIO()
        pillow_heif.from_pillow(Image.open(io.BytesIO(PAIR["light"]))).save(plain)
        for what, heic, wrong in (("one picture twice", twice, "its dark picture is .* levels away"), ("the two changed over", turned, "its light picture is .* levels away"),
                                  ("another design", packs.mac(OTHER), "its light picture is .* levels away"), ("a smaller size", packs.mac(SMALL), "its light picture has 160 x 90 pixels"),
                                  ("no mark", plain.getvalue(), "does not say which"), ("a wrong mark", good.replace(b"apple_desktop:apr", b"apple_desktop:xyz"), "does not say which"),
                                  ("half a file", good[:len(good) // 2], "."), ("nothing", b"", "cannot be read")):
            with self.subTest(what):
                self.assertRegex(packs.look(heic, PAIR) or "", wrong)


class Real(unittest.TestCase):
    def test_the_names_of_the_designs_leave_the_kinds_alone(self):
        for pair in LISTED["pairs"]:
            for kind in packs.KINDS:
                said = packs.NAME.fullmatch(packs.name(pair["id"], kind, "1.2.0"))
                self.assertEqual((said["design"], said["kind"]), (pair["id"], kind))
                self.assertFalse(pair["id"].endswith(f"-{kind}") or pair["id"] == kind)

    def test_a_kind_has_its_own_ending(self):
        for name in ("impossible-wallpapers-silk-mac-1.2.0.zip", "impossible-wallpapers-silk-gnome-1.2.0.heic", "impossible-wallpapers-silk-windows-1.2.0.heic", "impossible-wallpapers-silk-1.2.0.zip",
                     "impossible-wallpapers-silk-linux-1.2.0.zip", "impossible-wallpapers-silk-mac-1.2.0.heic.zip", "impossible-wallpapers-silk-mac-1.2.0.heic\n"):
            self.assertIsNone(packs.NAME.fullmatch(name), name)

    def test_what_a_system_runs_is_plain_text(self):
        """Windows PowerShell 5.1 reads a file without a mark in the code page of the country."""
        for path in (ROOT / "install").iterdir():
            self.assertTrue(path.read_bytes().isascii(), path.name)
            self.assertNotIn(b"\r", path.read_bytes(), path.name)


if __name__ == "__main__":
    unittest.main()
