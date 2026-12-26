"""A website of this repository in which one design more has tall pictures, and each has the files that change with the day: python3 tests/tall_site.py build/tall, then
tools/common/browser/all.sh build/tall. The page of today shows those only once a design, and a release, has them."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NAME = "vesper"     # not the default, so the browser check changes to it, and back


def main(out):
    if out.exists():
        sys.exit(f"{out} exists already; name a new folder")
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / "copy"
        subprocess.run(["git", "clone", "-q", "--shared", str(ROOT), str(copy)], check=True)
        for name in ("tools", "site", "docs", "manifest.json"):     # as they stand here, committed or not
            path = copy / name
            shutil.rmtree(path) if path.is_dir() else path.unlink()
            if (ROOT / name).is_dir():
                shutil.copytree(ROOT / name, path, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            else:
                shutil.copy(ROOT / name, path)
        text = (copy / "manifest.json").read_text()
        (copy / "manifest.json").write_text(text.replace(f'"id": "{NAME}",', f'"id": "{NAME}", "phone": true,', 1))
        (copy / "wallpapers/phone").mkdir(exist_ok=True)
        for mode, colour in (("light", "#E8D8F0"), ("dark", "#2A1038")):
            Image.new("RGB", (1440, 3120), colour).save(copy / f"wallpapers/phone/{NAME}-{mode}.jpg", quality=90)
        now, start = json.loads((copy / "release.json").read_text()), "https://github.com/rizonesoft/ImpossibleWallpapers/releases/download/v0.0.0/impossible-wallpapers"
        packs = {pair["id"]: {kind: {"address": f"{start}-{pair['id']}-{kind}-0.0.0.{end}", "size": size} for kind, end, size in (("windows", "zip", 7_300_000), ("mac", "heic", 5_700_000), ("gnome", "zip", 13_600_000))} for pair in json.loads(text)["pairs"]}
        (copy / "release.json").write_text(json.dumps({"packs": packs} | now))
        for words in (["tools/cuts.py", "--write"], ["tools/website.py", "--out", str(out.resolve())]):
            subprocess.run([sys.executable, *words], cwd=copy, check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
