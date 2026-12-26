import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from io import BytesIO
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cuts
import release
import views
import website
from PIL import Image
from common.shell import Refused


def run(root, *words):
    return subprocess.run([sys.executable, *words], cwd=root, capture_output=True, text=True)


class Wallpapers(unittest.TestCase):
    def setUp(self):
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())

    def test_every_file_is_the_one_the_manifest_names(self):
        done = run(ROOT, "tools/cuts.py")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, f"{sum(len(p[m]) for p in self.listed['pairs'] for m in ('light', 'dark'))} pictures match"))

    def test_every_design_is_a_pair_and_the_default_is_one(self):
        for pair in self.listed["pairs"]:
            self.assertEqual([set(pair[m]) for m in ("light", "dark")], [{*cuts.originals(pair, m), *cuts.made(self.listed, pair[m]["master"]["size"])} for m in ("light", "dark")], pair["id"])
        self.assertIn(self.listed["default"]["pair"], [p["id"] for p in self.listed["pairs"]])

    def test_a_cut_keeps_its_focus_and_is_never_enlarged(self):
        self.assertEqual(cuts.box([2560, 1440], [1920, 1440], [0, 50]), (0, 0, 1920, 1440))
        self.assertEqual(cuts.box([2560, 1440], [1920, 1440], [100, 50]), (640, 0, 2560, 1440))
        for name, cut in self.listed["cuts"].items():
            self.assertTrue(all(c <= m for c, m in zip(cut["size"], self.listed["master"])), name)

    def test_a_changed_a_lost_and_an_unknown_picture_are_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            for name in ("tools", "wallpapers", "web"):
                shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            for name in ("manifest.json", "requirements.txt"):
                shutil.copy(ROOT / name, root)
            master = root / "wallpapers/silk-dark.jpg"
            master.write_bytes(master.read_bytes() + b"\0")
            (root / "web/vesper-light-1920.jpg").unlink()
            (root / "web/other.jpg").write_bytes(b"x")
            done = run(root, "tools/cuts.py")
            self.assertEqual(done.returncode, 1)
            self.assertEqual(done.stderr.split("\n")[:3], ["wallpapers/silk-dark.jpg differs from the manifest", "web/vesper-light-1920.jpg is missing", "web/other.jpg is not in the manifest"])
            # A master that was only renewed in the manifest leaves cuts of the older one behind.
            listed = json.loads((root / "manifest.json").read_bytes())
            listed["pairs"][0]["dark"]["master"] |= {"sha256": cuts.digest(master), "bytes": master.stat().st_size}
            (root / "manifest.json").write_text(json.dumps(listed))
            self.assertIn("web/silk-dark-1920.jpg was cut from an older master", run(root, "tools/cuts.py").stderr)
            listed["pairs"][0]["focus"] = [1, 1]
            (root / "manifest.json").write_text(json.dumps(listed))
            self.assertIn(f"web/{listed['pairs'][0]['id']}-light-tablet.jpg was cut for another size or around another focus", run(root, "tools/cuts.py").stderr)



class Broken(unittest.TestCase):
    """Two designs in a folder of their own, broken in every way a hand or a full disk can break them."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name) / "copy"
        skip = shutil.ignore_patterns(".git", ".private", "build", "node_modules", "todo", "reviews", "phase-runs", "*.jpg")
        shutil.copytree(ROOT, self.root, ignore=skip)
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())
        self.listed["pairs"] = self.listed["pairs"][:2]
        self.last = self.listed["pairs"][-1]
        for path in self.paths():
            (self.root / path).parent.mkdir(exist_ok=True)
            shutil.copy(ROOT / path, self.root / path)
        self.save()
        for words in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", "x"]):     # the website names its commit
            subprocess.run(["git", *words], cwd=self.root, check=True)

    def give(self, *modes, image=None):
        """The last design gets tall pictures, and the manifest is written with the tool."""
        self.last["phone"] = True
        (self.root / "wallpapers/phone").mkdir(exist_ok=True)
        for mode in modes or ("light", "dark"):
            (image or Image.new("RGB", (1440, 3120), "#E0E0E0" if mode == "light" else "#202020")).save(self.tall(mode), quality=90)
        self.save()

    def tall(self, mode):
        return self.root / f"wallpapers/phone/{self.last['id']}-{mode}.jpg"

    def written(self):
        done = run(self.root, "tools/cuts.py", "--write")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.listed = json.loads((self.root / "manifest.json").read_bytes())
        self.last = self.listed["pairs"][-1]
        return done.stdout.strip()

    def paths(self):
        return [row["path"] for pair in self.listed["pairs"] for mode in ("light", "dark") for row in pair[mode].values()]

    def save(self):
        (self.root / "manifest.json").write_text(json.dumps(self.listed, indent=2) + "\n")

    def state(self):
        return {str(p.relative_to(self.root)): cuts.digest(p) for f in ("wallpapers", "web", "manifest.json") for p in ([self.root / f] if f.endswith("json") else (self.root / f).rglob("*")) if p.is_file()}

    def refused(self, name, *commands):
        """Each command names the fault, without a traceback, and leaves every file as it was."""
        before = self.state()
        for words in commands or (["tools/cuts.py"], ["tools/cuts.py", "--write"], ["tools/website.py", "--out", "build/site"]):
            done = run(self.root, *words)
            self.assertIn(done.returncode, (1, 2), (name, words, done.stdout))
            self.assertIn(name, done.stderr, words)
            self.assertNotIn("Traceback", done.stderr, words)
        self.assertEqual(self.state(), before)
        self.assertFalse((self.root / "build/site").exists())

    def renew(self, mode, name):
        """The manifest takes a changed picture for the right one, as a careless edit would."""
        path = self.root / self.last[mode][name]["path"]
        self.last[mode][name] |= {"sha256": cuts.digest(path), "bytes": path.stat().st_size}
        if name == "master":
            for cut in set(self.last[mode]) - {"master"}:
                self.last[mode][cut]["of"] = cuts.digest(path)
        self.save()

    def test_a_manifest_that_is_no_json(self):
        (self.root / "manifest.json").write_text("{")
        self.refused("manifest.json is no JSON")

    def test_a_manifest_with_a_fault_in_its_last_design(self):
        del self.last["title"]
        self.save()
        self.refused(f"{self.last['id']} has no right 'title'")

    def test_every_other_fault_of_a_manifest_is_named(self):
        def spoil(change):
            listed = json.loads(json.dumps(self.listed))
            change(listed, listed["pairs"][-1])
            (self.root / "manifest.json").write_text(json.dumps(listed))
            with self.assertRaises(Refused) as raised:
                cuts.read(self.root)
            return str(raised.exception)
        for named, change in {
            "'pairs'": lambda m, p: m.update(pairs={}), "'licence'": lambda m, p: m.pop("licence"), "'schema_version'": lambda m, p: m.update(schema_version=2),
            "'master'": lambda m, p: m.update(master=[1920, 1080]), "is there twice": lambda m, p: p.update(id=m["pairs"][0]["id"]),
            "'pair'": lambda m, p: m["default"].update(pair="none"), "'mode'": lambda m, p: m["default"].update(mode="oops"),
            "'focus'": lambda m, p: p.update(focus=[50]), "'light'": lambda m, p: p.update(light=[]), "'colours'": lambda m, p: p.update(colours=["red"]),
            "larger than its master": lambda m, p: m["cuts"]["1920"].update(size=[3840, 2160]), "a design": lambda m, p: p.update(id=5)}.items():
            with self.subTest(named):
                self.assertIn(named, spoil(change))
        for value in (True, 1.0, "1"):
            self.assertIn("'schema_version'", spoil(lambda m, p: m.update(schema_version=value)))
        for name in ("640", "2560"):
            self.assertIn(f"the cut {name} is missing", spoil(lambda m, p: m["cuts"].pop(name)))
        self.assertIn("the cut 2560 is not 2560 x 1440", spoil(lambda m, p: m["cuts"]["2560"].update(size=[1920, 1080])))
        self.assertTrue(spoil(lambda m, p: p.update(id="../x")))
        (self.root / "manifest.json").write_text("[]")
        self.assertRaises(Refused, cuts.read, self.root)

    def test_a_row_that_no_size_asks_for(self):
        self.last["light"]["obsolete"] = {}
        self.save()
        self.assertIn(f"manifest.json: {self.last['id']} has a row 'obsolete' by light that is no size", cuts.faults(self.listed, self.root))

    def test_a_damaged_master_is_refused_although_its_digest_is_right(self):
        path = self.root / self.last["dark"]["master"]["path"]
        whole, tagged = path.read_bytes(), BytesIO()
        Image.new("RGB", (2560, 1440)).save(png := BytesIO(), "PNG")
        with Image.open(BytesIO(whole)) as image:
            image.save(tagged, "JPEG", exif=b"Exif\0\0MM\0*\0\0\0\x08\0\0\0\0\0\0")
        for data, why in ((whole[:1024], "is no whole JPEG"), (whole[:len(whole) // 2], "is no whole JPEG"), (png.getvalue(), "is no whole JPEG"), (tagged.getvalue(), "carries exif")):
            path.write_bytes(data)
            self.renew("dark", "master")
            self.refused(f"{self.last['dark']['master']['path']} {why}")

    def test_a_cut_of_another_picture_is_refused_although_its_digest_is_right(self):
        shutil.copy(self.root / self.listed["pairs"][0]["dark"]["1920"]["path"], self.root / self.last["dark"]["1920"]["path"])
        self.renew("dark", "1920")
        self.refused("is not the cut of")

    def test_damage_inside_a_cut_is_refused_although_its_digest_is_right(self):
        path = self.root / self.last["dark"]["1920"]["path"]
        whole = path.read_bytes()
        for at in (len(whole) // 3, len(whole) - 2000):     # the last scans of a JPEG change it by a few levels only
            path.write_bytes(whole[:at] + bytes(512) + whole[at + 512:])
            self.renew("dark", "1920")
            self.assertTrue(cuts.faults(self.listed, self.root), at)
        self.refused(self.last["dark"]["1920"]["path"])

    def test_the_readme_names_a_broken_manifest(self):
        del self.listed["default"]
        self.save()
        self.refused("manifest.json: it has no right 'default'", ["tools/readme.py"], ["tools/readme.py", "--write"])

    def larger(self, *size, modes=("light", "dark")):
        """The last design with originals of another size."""
        for mode in modes:
            path = self.root / f"wallpapers/{self.last['id']}-{mode}.jpg"
            cuts.picture(ROOT / path.relative_to(self.root), "it").resize(size).save(path, "JPEG", quality=90)

    def test_a_design_at_4k_stands_beside_one_that_is_smaller(self):
        self.larger(3840, 2160)
        self.save()
        done = run(self.root, "tools/cuts.py", "--write")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "22 pictures match"), done.stderr)
        listed = cuts.read(self.root)
        first, last = listed["pairs"]
        self.assertEqual((listed["master"], first["dark"]["master"]["size"], last["dark"]["master"]["size"]), ([2560, 1440], [2560, 1440], [3840, 2160]))
        self.assertEqual((first["dark"].get("2560"), last["dark"]["2560"]["path"]), (None, f"web/{last['id']}-dark-2560.jpg"))
        self.assertEqual(cuts.picture(self.root / last["dark"]["2560"]["path"], "it").size, (2560, 1440))
        for words in (["tools/readme.py", "--write"], ["tools/website.py", "--out", "build/site"]):
            done = run(self.root, *words)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Every original has 2560 x 1440 or more pixels.", (self.root / "README.md").read_text())
        page = (self.root / "build/site/index.html").read_text()
        self.assertIn("The largest wide file is the original at 2560 x 1440 or larger;", page)
        for pair, size, has in ((first, "3840 x 2160", False), (first, "2560 x 1440", True), (last, "3840 x 2160", True), (last, "2560 x 1440", True)):
            links = re.findall(rf'<a href="/([^"]+)" download aria-label="{pair["title"]} for the night, {size}">', page)
            self.assertEqual(len(links), int(has), (pair["id"], size))
            for path in links:
                self.assertEqual("{} x {}".format(*cuts.picture(self.root / "build/site" / path, "it").size), size)
        import release
        (self.root / "CHANGELOG.md").write_text("# Changes\n\n## 9.9.9\n\nA test.\n")
        with mock.patch.object(release, "current", return_value=("9.9.9", "", "A test.")):
            _, files = release.contents(self.root)
        with zipfile.ZipFile(BytesIO(files[f"impossible-wallpapers-{last['id']}-9.9.9.zip"])) as archive:
            self.assertIn(f"{last['id']}-dark-2560.jpg", archive.namelist())
        # The size of a row is the one of its file, and a cut that the original already is has no row.
        last["dark"]["master"]["size"] = last["light"]["master"]["size"] = [5120, 2880]
        self.assertIn(f"wallpapers/{last['id']}-dark.jpg is 3840 x 2160, not 5120 x 2880", cuts.faults(listed, self.root))
        first["dark"]["2560"] = first["dark"]["1920"]
        self.assertIn(f"manifest.json: {first['id']} has a row '2560' by dark, and its original is that size", cuts.faults(listed, self.root))
        for size in (None, 3840, [3840], [3840.0, 2160], "3840 x 2160", {}):
            last["dark"]["master"]["size"] = size
            self.assertIn(f"manifest.json: the original of {last['id']} by dark has no size: python3 tools/cuts.py --write", cuts.faults(listed, self.root))

    def test_an_original_grows_and_shrinks_again_through_a_broken_run(self):
        real = Path.replace

        def full(new, out):
            if out.name == "manifest.json":
                raise OSError(28, "No space left on device")
            return real(new, out)
        mine = {self.root / f"web/{self.last['id']}-{mode}-2560.jpg" for mode in ("light", "dark")}
        for size, count in (((3840, 2160), 22), ((2560, 1440), 20)):
            self.larger(*size)
            before = (self.root / "manifest.json").read_bytes()
            with mock.patch.object(Path, "replace", full), self.assertRaises(OSError):
                cuts.write(cuts.read(self.root), self.root)
            self.assertEqual((self.root / "manifest.json").read_bytes(), before)
            self.assertTrue(all(path.is_file() for path in mine))     # made on the way up, still there on the way down
            for path in mine:
                path.with_suffix(".new").write_bytes(b"half")     # a run that was killed inside a cut
            done = run(self.root, "tools/cuts.py", "--write")
            self.assertEqual((done.returncode, done.stdout.strip()), (0, f"{count} pictures match"), done.stderr)
        self.assertFalse(any(path.exists() or path.with_suffix(".new").exists() for path in mine))

    def test_an_original_of_a_wrong_size_is_refused_before_a_cut_is_made(self):
        for size, modes, why in (((1920, 1080), ("light", "dark"), "is 1920 x 1080, and an original has 2560 x 1440 at least"), ((3840, 2400), ("light", "dark"), "is 3840 x 2400, not of the shape of 2560 x 1440"),
                                 ((3840, 2160), ("dark",), "differ in size: 2560 x 1440 and 3840 x 2160")):
            for path in self.paths():
                shutil.copy(ROOT / path, self.root / path)
            self.larger(*size, modes=modes)
            self.refused(why, ["tools/cuts.py", "--write"])
            for mode in modes:
                self.last[mode]["master"]["size"] = list(size)
            named = "the two originals of" if "differ" in why else why
            self.assertTrue(any(named in fault for fault in cuts.faults(self.listed, self.root)), why)
            self.listed = json.loads((self.root / "manifest.json").read_bytes())
            self.last = self.listed["pairs"][-1]

    def test_a_design_with_tall_pictures_beside_one_without(self):
        wide = self.state()
        self.give()
        self.refused(f"wallpapers/phone/{self.last['id']}-light.jpg differs from the manifest", ["tools/cuts.py"], ["tools/website.py", "--out", "build/site"])     # only --write takes a new one
        self.assertEqual(self.written(), "22 pictures match")
        self.assertEqual(self.last["dark"]["phone"], {"path": f"wallpapers/phone/{self.last['id']}-dark.jpg", "sha256": cuts.digest(self.tall("dark")), "bytes": self.tall("dark").stat().st_size, "size": [1440, 3120]})
        self.assertNotIn("phone", self.listed["pairs"][0]["light"])
        sound = json.dumps(self.listed)
        both = ["tools/cuts.py"], ["tools/website.py", "--out", "build/site"]
        for field, value in (("size", [1440, 3121]), ("size", [1440.0, 3120.0]), ("size", None), ("bytes", 5), ("path", "wallpapers/silk-light.jpg"), ("sha256", "0" * 64)):     # a row that says something else
            self.last["dark"]["phone"][field] = value
            self.save()
            self.refused(f"wallpapers/phone/{self.last['id']}-dark.jpg", *both)
            self.listed = json.loads(sound)
            self.last = self.listed["pairs"][-1]
        self.last["light"]["phone"], kept = None, self.last["light"]["phone"]
        self.save()
        self.refused(f"wallpapers/phone/{self.last['id']}-light.jpg differs from the manifest", *both)
        self.last["light"]["phone"] = kept
        self.last["phone"] = False
        self.save()
        self.refused(f"{self.last['id']} has a row 'phone' by light that is no size", *both)
        self.assertEqual(run(self.root, "tools/cuts.py", "--write").returncode, 1)     # the files are nobody's now, and no tool deletes an original
        self.assertEqual(run(self.root, "tools/cuts.py").stderr, "".join(f"wallpapers/phone/{self.last['id']}-{mode}.jpg is not in the manifest\n" for mode in ("dark", "light")))
        for mode in ("light", "dark"):
            self.tall(mode).unlink()
        self.assertEqual(self.written(), "20 pictures match")
        self.assertEqual([set(self.last[mode]) & {"phone"} for mode in ("light", "dark")], [set(), set()])
        now = self.state()
        self.assertEqual({k: v for k, v in now.items() if k != "manifest.json"}, {k: v for k, v in wide.items() if k != "manifest.json"})

    def test_a_wrong_tall_picture_is_refused_by_every_command(self):
        path = f"wallpapers/phone/{self.last['id']}"
        self.give("light")
        self.refused(f"{path}-dark.jpg is missing")
        self.give()
        self.written()
        sound = self.tall("dark").read_bytes()
        big = BytesIO()
        Image.new("L", (64, 8200)).save(big, "JPEG")
        small = BytesIO()
        Image.new("RGB", (1080, 2340)).save(small, "JPEG")
        for spoilt, why in ((sound[:-400], "is no whole JPEG"), (big.getvalue(), "is 64 x 8200, more than 8192 on a side"), (small.getvalue(), "is 1080 x 2340, ")):
            self.tall("dark").write_bytes(spoilt)
            self.refused(f"{path}-dark.jpg {why}", ["tools/cuts.py", "--write"])
            self.refused(f"{path}-dark.jpg differs from the manifest", ["tools/cuts.py"], ["tools/website.py", "--out", "build/site"])
            self.last["dark"]["phone"] |= {"sha256": cuts.digest(self.tall("dark")), "bytes": len(spoilt)}     # a careless edit
            self.save()
            self.refused(f"{path}-dark.jpg {why}")
            self.tall("dark").write_bytes(sound)
            self.written()
        self.tall("dark").unlink()
        self.refused(f"{path}-dark.jpg is missing")

    def test_an_original_that_is_a_link_to_another_folder_is_refused(self):
        self.give()
        self.written()
        with tempfile.TemporaryDirectory() as there:
            for path in (self.tall("dark"), self.root / f"wallpapers/{self.last['id']}-dark.jpg"):
                other = Path(there) / path.name
                path.rename(other)     # the same bytes, so only the place is wrong
                path.symlink_to(other)
                self.refused(f"'{path.relative_to(self.root)}' is not a file of wallpapers/", ["tools/cuts.py"], ["tools/cuts.py", "--write"], ["tools/website.py", "--out", "build/site"])
                path.unlink()
                other.rename(path)

    def test_the_word_and_the_size_of_tall_pictures(self):
        for change, why in ((lambda m: m["pairs"][-1].update(phone="yes"), "has no right 'phone'"), (lambda m: m["pairs"][-1].update(phone=1), "has no right 'phone'"), (lambda m: m["pairs"][-1].update(phone=None), "has no right 'phone'"),
                            (lambda m: m.update(phone=[1440, 3000]), "it has no right 'phone'"), (lambda m: m.update(phone=[1440.0, 3120.0]), "it has no right 'phone'"), (lambda m: m.pop("phone"), "it has no right 'phone'"), (lambda m: m["cuts"].update(phone={"size": [100, 100], "for": "x"}), "a cut is named phone")):
            listed = json.loads(json.dumps(self.listed))
            change(listed)
            (self.root / "manifest.json").write_text(json.dumps(listed))
            self.assertRaisesRegex(Refused, why, cuts.read, self.root)

    def test_tall_pictures_come_through_a_broken_run(self):
        self.give()
        before = (self.root / "manifest.json").read_bytes()

        def full(new, out):
            raise OSError(28, "No space left on device")
        with mock.patch.object(Path, "replace", full), self.assertRaises(OSError):
            cuts.write(cuts.read(self.root), self.root)
        self.assertEqual((self.root / "manifest.json").read_bytes(), before)
        self.assertEqual(self.written(), "22 pictures match")

    def test_the_website_offers_tall_pictures_where_there_are_any(self):
        first, last = self.listed["pairs"][0], self.last
        page = lambda: (self.root / "build/site/index.html").read_text()

        def build():
            shutil.rmtree(self.root / "build", ignore_errors=True)
            done = run(self.root, "tools/website.py", "--out", "build/site")
            self.assertEqual(done.returncode, 0, done.stderr)
        build()
        self.assertIn("A laptop, a tablet and a phone lose the sides, so each", page())
        self.assertNotIn("1440 x 3120</b>", page())
        self.assertRegex(page(), r'Phone<span id="wide">, the middle of the tablet picture</span><span id="tall" hidden>')
        self.give()
        self.written()
        build()
        self.assertIn("and so does a phone where a design has no tall picture of its own, so each", page())
        self.assertIn("The tall ones for phones, at 1440 x 3120, are originals too.", page())
        links = re.findall(rf'<a href="/(wallpapers/phone/{last["id"]}-(light|dark)\.jpg)" download="([^"]+)" aria-label="([^"]+)">', page())
        self.assertEqual([(name, words) for _, _, name, words in links], [(f"{last['id']}-{m}-phone.jpg", f"{last['title']} for the {d}, 1440 x 3120") for m, d in (("light", "day"), ("dark", "night"))])
        for path, mode, *_ in links:
            self.assertEqual(cuts.digest(self.root / "build/site" / path), self.last[mode]["phone"]["sha256"])
        with zipfile.ZipFile(self.root / "build/site/download/impossible-wallpapers.zip") as archive:
            want = {f"{p['id']}-{m}.jpg": p[m]["master"]["sha256"] for p in self.listed["pairs"] for m in ("light", "dark")} | {f"{last['id']}-{m}-phone.jpg": self.last[m]["phone"]["sha256"] for m in ("light", "dark")}
            self.assertEqual({n: cuts.sha256(archive.read(n)).hexdigest() for n in archive.namelist() if n != "LICENSE.txt"}, want)
        self.listed["default"]["pair"] = last["id"]
        self.save()
        build()
        self.assertRegex(page(), rf'src="/wallpapers/phone/{last["id"]}-light\.jpg" alt="" data-mode="light" data-cut="phone"')
        self.assertRegex(page(), rf'<span id="wide" hidden>.*?<span id="tall">, 1440 x 3120 <a href="/wallpapers/phone/{last["id"]}-light\.jpg" download="{last["id"]}-light-phone\.jpg"')
        self.assertNotEqual(first["id"], last["id"])

    def test_the_readme_and_the_release_count_and_hold_tall_pictures(self):
        def told():
            done = run(self.root, "tools/readme.py", "--write")
            self.assertEqual(done.returncode, 0, done.stderr)
            return (self.root / "README.md").read_text()
        self.assertIn("**2 designs, 4 pictures.** Every original has 2560 x 1440 pixels. The default", told())
        self.give()
        self.written()
        self.assertIn("**2 designs, 6 pictures.** Every wide original has 2560 x 1440 pixels. 1 of them has tall pictures for phones as well, at 1440 x 3120. The default", told())
        first, last = self.listed["pairs"]
        version, files = release.build(self.root, self.root / "build/release")
        there = {p.name: p.read_bytes() for p in (self.root / "build/release").iterdir()}
        self.assertEqual(there, files)
        sums = dict(line.split("  ")[::-1] for line in there["SHA256SUMS"].decode().splitlines())
        self.assertEqual(sums, {n: cuts.sha256(b).hexdigest() for n, b in there.items() if n.endswith((".zip", ".heic"))})
        release.build(self.root, self.root / "build/again")
        self.assertEqual({p.name: p.read_bytes() for p in (self.root / "build/again").iterdir()}, there)

        def held(name):
            with zipfile.ZipFile(BytesIO(files[name])) as archive:
                self.assertEqual(len(archive.namelist()), len(set(archive.namelist())))
                return {n: cuts.sha256(archive.read(n)).hexdigest() for n in archive.namelist() if n != "LICENSE.txt"}
        wide = lambda pair: {f"{pair['id']}-{m}.jpg": pair[m]["master"]["sha256"] for m in ("light", "dark")}
        tall = {f"{last['id']}-{m}-phone.jpg": last[m]["phone"]["sha256"] for m in ("light", "dark")}
        cut = lambda pair: {f"{pair['id']}-{m}-{n}.jpg": pair[m][n]["sha256"] for m in ("light", "dark") for n in pair[m] if n not in ("master", "phone")}
        self.assertEqual(held(f"impossible-wallpapers-{version}.zip"), wide(first) | wide(last) | tall)
        self.assertEqual(held(f"impossible-wallpapers-{first['id']}-{version}.zip"), wide(first) | cut(first))
        self.assertEqual(held(f"impossible-wallpapers-{last['id']}-{version}.zip"), wide(last) | cut(last) | tall)

    def test_another_pillow_is_named(self):
        with mock.patch.object(cuts.Image, "__version__", "1.0"):
            self.assertRaisesRegex(Refused, "Pillow 1.0 is not the one of requirements.txt", cuts.faults, self.listed, self.root)

    def test_a_write_that_breaks_off_leaves_every_file_whole(self):
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())     # all designs
        self.last = self.listed["pairs"][-1]
        self.last["focus"] = [20, 50]
        made = cuts.made(self.listed, self.last["dark"]["master"]["size"])
        count, real, asked, total = 2 * len(made), Path.replace, [], len(self.paths())
        for at in (1, count, count + 1):     # a cut, the last cut, the manifest
            for path in self.paths():
                (self.root / path).parent.mkdir(exist_ok=True)
                shutil.copy(ROOT / path, self.root / path)
            self.save()
            before = self.state()
            asked.clear()

            def replace(new, out):
                asked.append(out.name)
                if len(asked) == at:
                    raise OSError(28, "No space left on device")
                return real(new, out)
            with mock.patch.object(Path, "replace", replace), self.assertRaises(OSError):
                cuts.write(cuts.read(self.root), self.root)
            self.assertEqual((len(asked), asked[-1] == "manifest.json"), (at, at == count + 1))
            now = self.state()
            self.assertEqual((now.keys(), now["manifest.json"]), (before.keys(), before["manifest.json"]))
            for path in self.paths():
                cuts.picture(self.root / path, path)
            done = run(self.root, "tools/cuts.py", "--write")     # it looks at everything once it has written
            self.assertEqual((done.returncode, done.stdout.strip()), (0, f"{total} pictures match"), at)
            self.assertNotEqual(self.state()[self.last["dark"]["tablet"]["path"]], before[self.last["dark"]["tablet"]["path"]])


class Documents(unittest.TestCase):
    def test_no_row_of_a_table_is_too_long_to_read(self):
        for path in (ROOT / "README.md", *(ROOT / "docs").glob("*.md")):
            for n, line in enumerate(path.read_text().splitlines(), 1):
                if line.startswith("| "):
                    self.assertLessEqual(len(line), 120, f"{path.name}:{n}")

    def test_what_is_said_of_tall_pictures_is_what_the_tools_do(self):
        sizes, quality = ((ROOT / f"docs/{name}.md").read_text() for name in ("sizes", "quality"))
        tall = "{} x {}".format(*cuts.TALL)
        self.assertIn(f"| `wallpapers/phone/<design>-<light or dark>.jpg` | {tall} | 19.5:9 |", sizes)
        self.assertEqual(cuts.TALL[1] / cuts.TALL[0], 19.5 / 9)
        self.assertIn(f"| Tall original | {tall}, ", quality)
        self.assertIn("on phones of " + ", ".join("{} x {}".format(*s) for s in views.PHONES[:-1]) + " and {} x {}".format(*views.PHONES[-1]), quality)
        self.assertIn("between {} and {} percent of the width and {} and {} percent of the height".format(views.CLOCK[0], views.CLOCK[2], views.CLOCK[1], views.CLOCK[3]), quality)
        self.assertIn(f"{views.LARGE:g}:1", quality)
        have = any(p.get("phone") for p in json.loads((ROOT / "manifest.json").read_bytes())["pairs"])
        self.assertEqual("No design has tall pictures yet." in sizes, not have)
        said = "".join((ROOT / name).read_text() for name in ("docs/sizes.md", "docs/quality.md", "README.md", "design/SPEC.md", "site/index.html"))
        for wrong in ("every file is cut", "all others are cut", "All other files are cut"):
            self.assertNotIn(wrong.lower(), said.lower())


class Downloads(unittest.TestCase):
    def test_the_credit_names_the_pictures_the_licence_and_a_change(self):
        lines = re.findall(r"(?m)^Wallpaper: .*$", (ROOT / "docs/use.md").read_text())
        self.assertEqual([all(w in line for w in ("https://wallpapers.impossibleos.co", "https://creativecommons.org/licenses/by/4.0/")) for line in lines], [True, True])
        self.assertIn("cropped", lines[1])

    def test_any_number_of_designs_has_a_word_or_digits(self):
        try:
            words = [website.number(n) for n in (1, 10, 11, 40)]
        except IndexError as error:
            self.fail(f"an eleventh design ends the build: {error}")
        self.assertEqual(words, ["One", "Ten", "11", "40"])

    def test_every_link_leads_to_the_picture_it_names(self):
        listed = json.loads((ROOT / "manifest.json").read_bytes())
        with tempfile.TemporaryDirectory() as place:
            done = run(ROOT, "tools/website.py", "--out", place + "/site")
            self.assertEqual(done.returncode, 0, done.stderr)
            site = Path(place) / "site"
            page = (site / "index.html").read_text()
            for pair in listed["pairs"]:
                for colour in pair["colours"]:
                    self.assertIn(f'<span class="sr">{colour}</span>', page)     # a screen reader gets the colours
            links = re.findall(r'<a href="([^"]+)" download(?:="[^"]+")? aria-label="([^"]+)">', page)
            want = {}
            for pair in listed["pairs"]:
                for mode, day in (("light", "day"), ("dark", "night")):
                    for name in pair[mode].keys() - {"640"}:
                        size = pair[mode][name]["size"]
                        want[f"{pair['title']} for the {day}, {size[0]} x {size[1]}"] = pair[mode][name]["sha256"]
            self.assertEqual((len(links), len(want)), (sum(len(p[m]) - 1 for p in listed["pairs"] for m in ("light", "dark")),) * 2)
            self.assertEqual({label: cuts.digest(site / path[1:]) for path, label in links}, want)
            with zipfile.ZipFile(site / "download/impossible-wallpapers.zip") as archive:
                names = archive.namelist()
                self.assertEqual(sorted(names), sorted(["LICENSE.txt", *(cuts.title(path) for p in listed["pairs"] for m in ("light", "dark") for path in cuts.originals(p, m).values())]))
                self.assertEqual(archive.read("LICENSE.txt"), (ROOT / "LICENSE").read_bytes())
                for pair in listed["pairs"]:
                    for mode in ("light", "dark"):
                        self.assertEqual(cuts.sha256(archive.read(f"{pair['id']}-{mode}.jpg")).hexdigest(), pair[mode]["master"]["sha256"])


if __name__ == "__main__":
    unittest.main()
