import io
import json
import re
import sys
import unittest
import zipfile
from html import escape
from pathlib import Path
from unittest import mock

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import cuts
import views
import website
from common import shell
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
                self.assertEqual(re.findall(r'<span class="sr">(#[0-9A-Fa-f]{6})</span></li>', page), pair["colours"])
                for mode, side in (("light", "day"), ("dark", "night")):
                    self.assertIn(f'<img class="{side}" id="{side}" src="/{pair[mode]["1920"]["path"]}"', page)
                files = set(re.findall(r'href="/((?:web|wallpapers)/[^"]+)" download', page))
                self.assertEqual(files, {row["path"] for mode in ("light", "dark") for cut, row in pair[mode].items() if cut != "640"})     # every file of its own, and of no other design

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

if __name__ == "__main__":
    unittest.main()
