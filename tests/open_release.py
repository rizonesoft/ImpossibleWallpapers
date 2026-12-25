"""Opens every archive of a release with the program the system has for it, and compares what comes out with manifest.json.

    python tests/open_release.py build/release

release.yml runs it on Windows, Mac and Linux before anything is public.
"""
import json
import os
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAY = {"win32": lambda zip_, to: ["powershell", "-NoProfile", "-NonInteractive", "-Command", f"$ErrorActionPreference = 'Stop'; Expand-Archive -LiteralPath '{zip_}' -DestinationPath '{to}'"],
       "darwin": lambda zip_, to: ["ditto", "-x", "-k", zip_, to]}


def look(folder, way):
    listed = json.loads((ROOT / "manifest.json").read_bytes())
    digest = lambda path: sha256(path.read_bytes()).hexdigest()
    name = lambda path: path.rpartition("/")[2].replace(".jpg", "-phone.jpg" if path.startswith("wallpapers/phone/") else ".jpg")     # as tools/cuts.py names it, which needs Pillow
    held = lambda rows: {name(row["path"]): row["sha256"] for row in rows} | {"LICENSE.txt": digest(ROOT / "LICENSE")}
    version = json.loads((ROOT / "family.json").read_bytes())["version"]
    want = {f"impossible-wallpapers-{version}.zip": held(pair[mode][kind] for pair in listed["pairs"] for mode in ("light", "dark") for kind in ("master", "phone") if kind in pair[mode])}
    want |= {f"impossible-wallpapers-{pair['id']}-{version}.zip": held(row for mode in ("light", "dark") for row in pair[mode].values()) for pair in listed["pairs"]}
    # PowerShell 7 hands its modules down, and the PowerShell of Windows cannot open an archive with those. Nobody else sets this.
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    sums = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS").read_text().splitlines())
    assert {p.name for p in folder.glob("*.zip")} == set(sums) == set(want), "these are not the archives of this version, or SHA256SUMS does not name them"
    for archive, said in sums.items():
        assert digest(folder / archive) == said, f"{archive} has another digest"
        with tempfile.TemporaryDirectory() as place:
            to = Path(place).resolve() / "out"
            subprocess.run([str(w) for w in way((folder / archive).resolve(), to)], check=True, env=env)
            files = [p for p in to.rglob("*") if p.is_file()]
            out = {p.relative_to(to).as_posix(): digest(p) for p in files}
            assert out == want[archive], f"{archive} does not hold what the manifest says: {sorted(out.items() ^ want[archive].items())}"
    return f"{len(sums)} archives, {sum(len(w) - 1 for w in want.values())} pictures: all right"


if __name__ == "__main__":
    print(look(Path(sys.argv[1]), WAY.get(sys.platform, lambda zip_, to: ["unzip", "-q", zip_, "-d", to])))
