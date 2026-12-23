import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cuts


def run(root, *words):
    return subprocess.run([sys.executable, *words], cwd=root, capture_output=True, text=True)


class Wallpapers(unittest.TestCase):
    def setUp(self):
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())

    def test_every_file_is_the_one_the_manifest_names(self):
        done = run(ROOT, "tools/cuts.py")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "50 pictures match"))

    def test_every_design_is_a_pair_and_the_default_is_one(self):
        for pair in self.listed["pairs"]:
            self.assertEqual([set(pair[m]) for m in ("light", "dark")], [{"master", *self.listed["cuts"]}] * 2, pair["id"])
        self.assertIn(self.listed["default"]["pair"], [p["id"] for p in self.listed["pairs"]])

    def test_a_cut_keeps_its_focus_and_is_never_enlarged(self):
        self.assertEqual(cuts.box([2560, 1440], [1920, 1440], [0, 50]), (0, 0, 1920, 1440))
        self.assertEqual(cuts.box([2560, 1440], [1920, 1440], [100, 50]), (640, 0, 2560, 1440))
        for name, cut in self.listed["cuts"].items():
            self.assertTrue(all(c <= m for c, m in zip(cut["size"], self.listed["master"])), name)

    def test_a_changed_a_lost_and_an_unknown_picture_are_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "build", "node_modules", "identity"))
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


if __name__ == "__main__":
    unittest.main()
