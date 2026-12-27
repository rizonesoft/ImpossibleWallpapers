"""Opens every archive of a release with the program the system has for it, and compares what comes out with manifest.json.
The packs that change with the day are used on their systems by systems.yml; here each holds the right pictures and is listed.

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
    given = {}     # what a pack holds beside the pictures: a digest, or None for a file that systems.yml looks at
    for pair in listed["pairs"]:
        two, start = held(pair[mode]["master"] for mode in ("light", "dark")), f"impossible-wallpapers-{pair['id']}"
        two["pictures.sha256"] = sha256("".join(f"{pair[mode]['master']['sha256']}  {pair['id']}-{mode}.jpg\n" for mode in ("light", "dark")).encode()).hexdigest()
        given[f"{start}-gnome-{version}.zip"] = two | {"how.txt": None, **{name: digest(ROOT / "install" / name) for name in ("gnome.sh", "Use.sh", "Remove.sh")}}
        given[f"{start}-windows-{version}.zip"] = two | {"how.txt": None, "Use.cmd": None, "Remove.cmd": None, "windows.ps1": digest(ROOT / "install/windows.ps1")} | {f"{pair['id']}-{mode}.themepack": None for mode in ("light", "dark")}
    want |= given
    macs = {f"impossible-wallpapers-{pair['id']}-mac-{version}.heic" for pair in listed["pairs"]}
    # PowerShell 7 hands its modules down, and the PowerShell of Windows cannot open an archive with those. Nobody else sets this.
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    sums = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS").read_text().splitlines())
    assert {p.name for p in folder.iterdir()} - {"SHA256SUMS", "notes.md"} == set(sums) == set(want) | macs, "these are not the archives of this version, or SHA256SUMS does not name them"
    for archive, said in sums.items():
        assert digest(folder / archive) == said, f"{archive} has another digest"
        if archive in macs:
            continue
        with tempfile.TemporaryDirectory() as place:
            to = Path(place).resolve() / "out"
            subprocess.run([str(w) for w in way((folder / archive).resolve(), to)], check=True, env=env)
            files = [p for p in to.rglob("*") if p.is_file()]
            out = {p.relative_to(to).as_posix(): digest(p) for p in files}
            out |= {name: None for name, said in want[archive].items() if said is None and name in out}
            assert out == want[archive], f"{archive} does not hold what the manifest says: {sorted(map(str, out.items() ^ want[archive].items()))}"
    return f"{len(sums)} archives, {sum(n.endswith(".jpg") for w in want.values() for n in w)} pictures: all right"


if __name__ == "__main__":
    print(look(Path(sys.argv[1]), WAY.get(sys.platform, lambda zip_, to: ["unzip", "-q", zip_, "-d", to])))
