import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
import zipfile
from html import escape, unescape
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import cuts
import readme
import views
import website
from common import drift, shell
from common import readme as common_readme
from common.test_common import Archive, Container, Drift, Newest, Pages     # noqa: F401  the tests of the site kit


class Site(Pages):
    build = staticmethod(website.build)
    pairs = cuts.read(shell.ROOT)["pairs"]

    def page(self, pair):
        return self.files[f"{pair['id']}/index.html"].decode()

    def test_each_design_has_its_page_its_archive_and_its_shared_picture(self):
        for pair in self.pairs:
            name, page = pair["id"], self.page(pair)
            with self.subTest(name):
                with zipfile.ZipFile(io.BytesIO(self.files[f"download/impossible-wallpapers-{name}.zip"])) as held:
                    self.assertEqual({n: held.read(n) for n in held.namelist()}, {f"{name}-{mode}.jpg": self.files[pair[mode]["master"]["path"]] for mode in ("light", "dark")} | {"LICENSE.txt": self.files["LICENSE.txt"]})
                picture = re.search(r'<meta property="og:image" content="[^"]*?/(web/[^"]*)">', page)[1]
                size = [int(re.search(rf'<meta property="og:image:{side}" content="(\d+)">', page)[1]) for side in ("width", "height")]
                self.assertTrue(picture.startswith(f"web/{name}-"))
                self.assertEqual(list(Image.open(io.BytesIO(self.files[picture])).size), size)
                self.assertIn(f"/{name}/</loc>", self.files["sitemap.xml"].decode())
                self.assertIn(f'<a href="/{name}/">', self.files["index.html"].decode())
                self.assertIn(f"<h1>{escape(pair['title'])}</h1><p class=\"lead\">{escape(pair['line'])}</p>", page)
                self.assertIn(f"<p>{escape(pair['about'])}</p>", page)
                self.assertEqual(re.findall(r'<li style="background:([^"]*)" title="([^"]*)"><span class="sr">([^<]*)</span></li>', page), [(c, c, c) for c in pair["colours"]])
                self.assertEqual(unescape(re.search("<title>(.*?)</title>", page)[1]), f"{pair['title']}: a free wallpaper for the day and for the night")
                self.assertEqual(unescape(re.search('<meta name="description" content="([^"]*)">', page)[1]), "{} A pair of free desktop wallpapers in light and dark, up to {} x {}, for Windows, Mac, Linux and phones.".format(pair["line"], *pair["light"]["master"]["size"]))
                for mode, side in (("light", "day"), ("dark", "night")):
                    self.assertIn(f'<img class="{side}" id="{side}" src="/{pair[mode]["1920"]["path"]}"', page)
                files = set(re.findall(r'href="/((?:web|wallpapers)/[^"]+)" download', page))
                self.assertEqual(files, {row["path"] for mode in ("light", "dark") for cut, row in pair[mode].items() if cut != "640"})     # every file of its own, and of no other design

    def test_the_manifest_of_the_website_is_the_one_of_the_repository(self):
        self.assertEqual(self.files["manifest.json"], (shell.ROOT / "manifest.json").read_bytes())

    def test_a_design_without_files_for_the_systems_keeps_its_pictures(self):
        now = json.loads((shell.ROOT / "release.json").read_bytes())
        for given in ({}, now | {"packs": {name: files for name, files in now["packs"].items() if name != self.pairs[0]["id"]}}):
            site = shell.Site(commit="0" * 40)
            loads = json.loads
            with mock.patch.object(website.json, "loads", side_effect=lambda text: given if loads(text) == now else loads(text)), mock.patch.object(website, "archive", return_value=b"PK"):
                website.build(site)
            for n, pair in enumerate(self.pairs):
                page = site.files[f"{pair['id']}/index.html"].decode()
                self.assertEqual('class="packs"' in page, bool(given) and n > 0, pair["id"])
                self.assertIn(f'href="/{pair["dark"]["master"]["path"]}" download', page)

    def test_a_clock_has_the_colour_that_was_measured(self):
        for pair in self.pairs:
            found = re.findall(r'<span class="clock (day|night)" style="color:(#\w{6})"', self.page(pair))
            if not pair.get("phone"):
                self.assertEqual(found, [])
                continue
            want = []
            for mode, day in (("light", "day"), ("dark", "night")):
                worst = views.clocks(Image.open(shell.ROOT / pair[mode]["phone"]["path"]).convert("RGB"))
                want.append((day, max(worst, key=lambda colour: worst[colour][0])))
                self.assertGreaterEqual(worst[want[-1][1]][0], views.LARGE)
            self.assertEqual(found, want * len(views.PHONES), pair["id"])

    def test_a_design_with_the_name_of_a_folder_is_refused(self):
        listed = cuts.read(shell.ROOT)
        listed["pairs"][1]["id"] = "web"
        with mock.patch.object(cuts, "read", return_value=listed), mock.patch.object(cuts, "faults", return_value=[]):
            self.assertRaisesRegex(shell.Refused, "web is a folder of the website, and cannot be a design", website.build, shell.Site(commit="0" * 40))


del Pages     # it runs as Site, with the pages of this repository


class Ours(unittest.TestCase):
    """The rows of family.json here, and the website of this repository, with the shared tools: not only their own examples."""
    REPAIR = """
import os, signal, sys
from pathlib import Path
sys.path.insert(0, {tools!r})
from common import drift
source, here, count = Path({source!r}), Path({here!r}), {count}
drift.ROOT, drift.facts = here, lambda *_: {{"rows": [{row!r}]}}
held = {{str(p.relative_to(source)): p for p in (source / "tools/common").rglob("*") if p.is_file() and not {{"node_modules", "__pycache__"}} & set(p.parts)}}
drift.tree = lambda owner: ("c" * 40, {{name: (drift.blob(p.read_bytes()), bool(p.stat().st_mode & 0o100)) for name, p in held.items()}})
drift.get = lambda address, **_: held[address.split("c" * 40 + "/")[1]].read_bytes()
real = Path.replace
def replace(self, target):
    global count
    done = real(self, target)
    if "kept" not in Path(target).parts:
        count -= 1
        if not count:
            os.kill(os.getpid(), signal.SIGKILL)
    return done
Path.replace = replace
sys.argv = ["drift.py", *{words!r}]
sys.exit(drift.main())
"""

    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name)
        self.rows = shell.facts()["rows"]

    def copy(self, *names, **texts):
        for name in names:
            to = self.root / name
            to.parent.mkdir(parents=True, exist_ok=True)
            if (shell.ROOT / name).is_dir():
                shutil.copytree(shell.ROOT / name, to, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            else:
                shutil.copy(shell.ROOT / name, to)
        for name, text in texts.items():
            (self.root / f"{name}.json").write_text(text)
        for words in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", *words], cwd=self.root, check=True)

    def files(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file() and not {".git", "__pycache__", "build"} & set(p.relative_to(self.root).parts)}

    def test_every_row_that_asks_somebody_says_what_is_wrong_with_the_answer(self):
        self.copy("family.json", "tools", "site/icons", "identity", "tests/logo.svg", "README.md", release='{"version": "1.0.0"}')
        built = self.root / "build/site"
        built.mkdir(parents=True)
        (built / "index.html").write_bytes(b"<!doctype html><p>right")
        (built / "site.json").write_text(json.dumps({"files": {"index.html": shell.digest(b"<!doctype html><p>right")}}))
        rows = [row for row in self.rows if row["name"] not in ("labels", "readme", "pictures")]     # these ask nobody
        self.assertLessEqual({"copy", "made", "live", "about", "family", "links"}, {row["kind"] for row in rows})
        html, silent = b"<!doctype html><p>busy", "nobody can say now"
        before = self.files()
        for answer, release, links in ((html, "unreachable", "in step"), (b"[]", "changed", "in step"), (b"{}", "unreachable", "in step"), (b"", "unreachable", "unreachable")):
            asks = lambda tool: ["-c", f"import io, runpy, sys, time, urllib.request; sys.path.insert(0, 'tools'); time.sleep = lambda s: None; urllib.request.urlopen = lambda *a, **k: io.BytesIO({answer!r}); from common import drift; drift.get = lambda *a, **k: {answer!r}; sys.argv = [{tool!r}, *sys.argv[1:]]; runpy.run_path({tool!r}, run_name='__main__')"]
            here = [row | {key: [sys.executable, *asks(row[key][1]), *row[key][2:]] for key in ("check", "make")} if row["kind"] == "made" else row for row in rows]
            self.assertEqual([row["check"][3:] for row in here if row["name"] == "release"], [["--newest"]])
            with mock.patch.object(drift, "ROOT", self.root), mock.patch.object(drift, "facts", lambda *_: shell.facts() | {"rows": here}), mock.patch.object(drift, "get", lambda *a, **k: answer), \
                    mock.patch.object(sys, "argv", ["drift.py", "--repair", "--built", str(built), "--report", str(self.root / "build/report.json")]), mock.patch("sys.stdout", io.StringIO()):
                self.assertEqual(drift.main(), 1)
            found = {row["name"]: row for row in json.loads((self.root / "build/report.json").read_text())}
            want = {row["name"]: {"live": "changed", "links": links}.get(row["kind"], "unreachable") for row in rows} | {"release": release}
            self.assertEqual({name: row["state"] for name, row in found.items()}, want, answer)
            self.assertIn(silent if release == "unreachable" else "and GitHub shows no release", found["release"]["faults"][0])
            self.assertIn(silent, found["importers"]["faults"][0])
            self.assertEqual(found["website"]["faults"][1:], ["index.html", "site.json"])
            self.assertEqual(self.files(), before)
        served = {"": b"<!doctype html><p>right", "site.json": (built / "site.json").read_bytes()}
        live = next(row for row in rows if row["kind"] == "live")
        for page, faults in ((served[""], []), (served[""][:-1] + b"T", ["1 of 2 files are not the built ones", "index.html"])):
            with mock.patch.object(drift, "get", lambda address, **_: (served | {"": page})[address.split("?")[0].split("/", 3)[3]]):
                self.assertEqual(drift.live(live, built), faults)

    def test_an_image_is_held_while_it_is_decoded(self):
        """Firefox clears away one that nobody holds, and decode() refuses: a good picture then counts as lost."""
        loose = re.compile(r"new Image\([^)]*\)(?:, *\{[^}]*(?:\$\{[^}]*\}[^}]*)*\}\))?\.decode\(")
        self.assertRegex("Object.assign(new Image(), {src: `/web/vesper-${m}-1920.jpg`}).decode()", loose)
        for path in (p for folder in ("site", "tools/browser", "tests") for p in (shell.ROOT / folder).rglob("*") if p.suffix in (".js", ".mjs")):
            self.assertNotRegex(path.read_text(), loose, path)

    def test_a_path_outside_its_folder_is_refused_for_each_copy(self):
        self.copy("family.json", "tools", "site/icons", "identity", "tests/logo.svg")
        before = self.files()
        for row in self.rows:
            if row["kind"] == "copy":
                source = next(iter((row.get("folders") or row["files"]).values()))
                listed = {"sha": "c" * 40, "truncated": False, "tree": [{"path": f"{source}/../../../x", "type": "blob", "mode": "100644", "sha": drift.blob(b"x")}]}
                with mock.patch.object(drift, "ROOT", self.root), mock.patch.object(drift, "get", lambda *a, **k: json.dumps(listed).encode()):
                    self.assertEqual(drift.look(row, mock.Mock(repair=True))["state"], "unreachable", row["name"])
        self.assertEqual(self.files(), before)

    def test_a_repair_of_the_kit_that_is_killed_is_ended_by_the_next(self):
        self.copy("tools/common")
        old = ["tools/common/drift.py", "tools/common/readme.py", "tools/common/shell.py"]
        right = self.files()
        for name in old:
            (self.root / name).write_bytes(b"old\n")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        (self.root / "tools/mine.txt").write_text("mine")
        row = next(row for row in self.rows if row["name"] == "site kit")

        def repair(count, *words):
            return subprocess.run([sys.executable, "-c", self.REPAIR.format(tools=str(shell.ROOT / "tools"), source=str(shell.ROOT), here=str(self.root), count=count, row=row, words=words)], capture_output=True, text=True)
        self.assertEqual(repair(1, "--repair").returncode, -signal.SIGKILL)
        now = self.files()
        parts = [name for name in now if shell.PART.fullmatch(Path(name).name)]
        self.assertTrue(parts)
        self.assertEqual(sorted(now[name] == b"old\n" for name in old), [False, True, True])
        self.assertEqual({name: data for name, data in now.items() if name not in parts}, right | {name: b"old\n" for name in old if now[name] == b"old\n"} | {"tools/mine.txt": b"mine"})
        done = repair(0, "--repair")
        self.assertEqual((done.returncode, done.stdout.count("not the file of the owner")), (0, 2), done.stdout + done.stderr)
        self.assertEqual(self.files(), right | {"tools/mine.txt": b"mine"} | {name: now[name] for name in parts})     # the parts stay as they were left
        done = repair(0)
        self.assertEqual((done.returncode, done.stdout), (0, "site kit: in step\n"), done.stderr)

    def test_a_website_that_nobody_looked_at_is_no_pass(self):
        done = subprocess.run([sys.executable, "tools/drift.py", "--live-only"], cwd=shell.ROOT, capture_output=True, text=True)
        self.assertEqual((done.returncode, "nothing was looked at" in done.stderr), (2, True), done.stderr)

    def test_a_refused_rename_leaves_the_readme_and_the_family_list(self):
        self.copy("family.json", "README.md")
        before, listed = self.files(), shell.facts()["links"]
        other = json.dumps({"members": [listed[0] | {"line": "Another line"}, *listed[1:]]}).encode()
        full = mock.patch.object(Path, "replace", side_effect=OSError(28, "full"))
        with mock.patch.object(drift, "ROOT", self.root), mock.patch.object(drift, "facts", lambda *_: json.loads((self.root / "family.json").read_text())), mock.patch.object(drift, "get", lambda *a, **k: other):
            with full, self.assertRaises(OSError):
                drift.family(True)
            self.assertEqual(self.files(), before)
            self.assertEqual(drift.family(True)[1:], (["family.json"], []))
        (self.root / "README.md").write_text(re.sub(r"(<!-- made:counts -->\n).*?(\n<!-- /made:counts -->)", r"\1old\2", (self.root / "README.md").read_text(), flags=re.S))
        before = self.files()
        with mock.patch.object(common_readme, "ROOT", self.root), mock.patch.object(sys, "argv", ["readme.py", "--write"]):
            with full, self.assertRaises(OSError):
                common_readme.main(readme.own())
            self.assertEqual(self.files(), before)
            self.assertEqual(common_readme.main(readme.own()), 0)
        self.assertNotEqual(self.files(), before)

    def test_a_lost_script_or_a_refused_rename_leaves_the_old_website(self):
        page, out = (shell.ROOT / "site/index.html").read_text(encoding="utf-8"), self.root / "site"
        old = {"old.html": b"old", shell.MARK: json.dumps({"repository": shell.facts()["repository"], "files": {"old.html": shell.digest(b"old")}}).encode()}
        shell.write(old, out)
        read, lost = Path.read_text, page + '<script src="/gone.js"></script>'
        text = lambda path, *a, **k: lost if path == shell.ROOT / "site/index.html" else read(path, *a, **k)
        words = []
        for broken in (mock.patch.object(Path, "read_text", text), mock.patch.object(shell, "exchange", side_effect=OSError("refused"))):
            with broken, mock.patch.object(sys, "argv", ["website.py", "--out", str(out)]), mock.patch("sys.stderr", io.StringIO()) as said:
                self.assertEqual(shell.main(website.build, ""), 2)
            words.append(said.getvalue())
            self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, old)
        self.assertRegex(words[0], r"^refused: dead links: index\.html: /gone\.js\n$")
        self.assertEqual(words[1], "refused: refused\n")     # it was whole, and only its place was refused


if __name__ == "__main__":
    unittest.main()
