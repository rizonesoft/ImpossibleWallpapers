"""A pair in the form in which a system changes it by itself: a file for macOS, a ZIP for Windows and a ZIP for GNOME.

tools/release.py puts them into a release. macOS takes one .heic with both pictures and a mark which one is for the dark.
Windows takes a theme for one light, and install/windows.ps1 for both. GNOME takes a list of backgrounds, which
install/gnome.sh writes, because it needs the whole path of each picture.
"""
import base64
import io
import plistlib
import re
import struct

import numpy
import pillow_heif
from PIL import Image

from common.shell import Refused, archive, digest, inside

MODES = ("light", "dark")
KINDS = {"windows": "zip", "mac": "heic", "gnome": "zip"}     # and how the name of each file ends
NAME = re.compile(rf"impossible-wallpapers-(?P<design>[a-z0-9]+(?:-[a-z0-9]+)*)-(?={'|'.join(rf'{kind}-[0-9.]+[.]{end}$' for kind, end in KINDS.items())})(?P<kind>[a-z]+)-[0-9.]+[a-z]+", re.ASCII)
APPLE = "http://ns.apple.com/namespace/1.0/"
MARK = plistlib.dumps({"l": 0, "d": 1}, fmt=plistlib.FMT_BINARY)     # which picture of the file is for the light and which for the dark
NEAR = 1.5     # levels of 255 that a picture in the .heic may differ from its original on average


def name(design, kind, version):
    return f"impossible-wallpapers-{design}-{kind}-{version}.{KINDS[kind]}"


def mac(pair):
    """The .heic of {"light": bytes, "dark": bytes}."""
    note = (f'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
            f'xmlns:apple_desktop="{APPLE}" apple_desktop:apr="{base64.b64encode(MARK).decode()}"/></rdf:RDF></x:xmpmeta>')
    both, out = pillow_heif.HeifFile(), io.BytesIO()
    for mode in MODES:
        both.add_from_pillow(Image.open(io.BytesIO(pair[mode])).convert("RGB"))
    both[0].info["xmp"] = note.encode()
    both.save(out, quality=85, primary_index=0)
    return out.getvalue()


def look(heic, pair):
    """What is wrong with a .heic of this pair, or None. It is read as a stranger would."""
    try:
        both = pillow_heif.open_heif(io.BytesIO(heic))
        marks = re.findall(rb'apple_desktop:apr="([^"]*)"', both[0].info.get("xmp") or b"")
        if len(both) != 2 or both.primary_index != 0 or [plistlib.loads(base64.b64decode(m, validate=True)) for m in marks] != [{"l": 0, "d": 1}]:
            return "it does not say which of two pictures is for the light and which for the dark"
        for mode, there in zip(MODES, both):
            want = Image.open(io.BytesIO(pair[mode])).convert("RGB")
            if there.size != want.size:
                return f"its {mode} picture has {there.size[0]} x {there.size[1]} pixels"
            if (far := abs(numpy.asarray(there.to_pillow().convert("RGB"), numpy.int16) - numpy.asarray(want, numpy.int16)).mean()) > NEAR:
                return f"its {mode} picture is {far:.1f} levels away from the original"
    except (ValueError, EOFError, OSError, SyntaxError, plistlib.InvalidFileException) as error:
        return f"it cannot be read ({type(error).__name__})"


def cabinet(files):
    """A .cab with {name: bytes} as they are: a theme pack is one, and the pictures are small already."""
    whole, entries, at = b"".join(files.values()), b"", 0
    blocks = [whole[i:i + 32768] for i in range(0, len(whole), 32768)]
    for path, content in files.items():
        entries += struct.pack("<IIHHHH", len(content), at, 0, 0x21, 0, 0x20) + path.encode("ascii") + b"\0"     # 1980-01-01, like in the ZIPs
        at += len(content)
    first = 36 + 8 + len(entries)
    return (struct.pack("<4sIIIIIBBHHHHH", b"MSCF", 0, first + len(whole) + 8 * len(blocks), 0, 36 + 8, 0, 3, 1, 1, len(files), 0, 0, 0)
            + struct.pack("<IHH", first, len(blocks), 0) + entries + b"".join(struct.pack("<IHH", 0, len(b), len(b)) + b for b in blocks))


def theme(title, mode, picture):
    lines = ["[Theme]", f"DisplayName={title}, {mode}", "", "[Control Panel\\Desktop]", f"Wallpaper=DesktopBackground\\{picture}", "TileWallpaper=0", "WallpaperStyle=10", "",
             "[VisualStyles]", "Path=%SystemRoot%\\resources\\themes\\Aero\\Aero.msstyles", "ColorStyle=NormalColor", "Size=NormalSize", "AutoColorization=0",
             f"SystemMode={mode.title()}", f"AppMode={mode.title()}", "", "[MasterThemeSelector]", "MTSM=DABJDKT", ""]     # Windows takes no theme without this word
    return "\r\n".join(lines).encode("ascii")


HOW = {"windows": """{title}, for Windows 11

Unpack the whole archive first. Then:

Use.cmd       both pictures, changed with the colour of your apps
Remove.cmd    back to the wallpaper from before; Settings, Apps, Installed apps can do it too

Only one of the two: open {design}-light.themepack or {design}-dark.themepack. It also sets the colour of Windows.
""", "gnome": """{title}, for GNOME

Unpack the whole archive first. Then, in Files, a right click and "Run as a Program" on

Use.sh        both pictures, changed with the style of GNOME
Remove.sh     back to the backgrounds from before

In a terminal: sh gnome.sh, and sh gnome.sh --remove
"""}
MORE = "\nMore: https://wallpapers.impossibleos.co/docs/use/\nCC BY 4.0, see LICENSE.txt\n"


def packed(root, row, pair):
    """{"windows": bytes, "gnome": bytes} of one design. They are the same every time."""
    design, title = row["id"], row["title"]
    both = {"LICENSE.txt": (root / "LICENSE").read_bytes()} | {f"{design}-{mode}.jpg": pair[mode] for mode in MODES}
    themes = {f"{design}-{mode}.themepack": cabinet({f"{design}-{mode}.theme": theme(title, mode, f"{design}-{mode}.jpg"), f"DesktopBackground\\{design}-{mode}.jpg": pair[mode]}) for mode in MODES}
    both["pictures.sha256"] = "".join(f"{digest(pair[mode])}  {design}-{mode}.jpg\n" for mode in MODES).encode()     # so that half a picture is never used
    how = {kind: {"how.txt": (text.format(title=title, design=design) + MORE).encode()} for kind, text in HOW.items()}
    how["windows"] = {name: text.replace(b"\n", b"\r\n") for name, text in (how["windows"] | {name: (root / "install" / name).read_bytes() for name in ("Use.cmd", "Remove.cmd")}).items()}
    return {"windows": archive(both | themes | how["windows"] | {"windows.ps1": (root / "install/windows.ps1").read_bytes()}),
            "gnome": archive(both | how["gnome"] | {name: (root / "install" / name).read_bytes() for name in ("gnome.sh", "Use.sh", "Remove.sh")}, runs=("Use.sh", "Remove.sh"))}


def make(root, listed, version, macs=None):
    """{name: bytes} of the packs. "macs" has .heic files that are made already: they are looked at, not made again."""
    files = {}
    for row in listed["pairs"]:
        design = row["id"]
        pair = {mode: inside(root, row[mode]["master"]["path"], "wallpapers").read_bytes() for mode in MODES}
        heic = name(design, "mac", version)
        if macs is None:
            files[heic] = mac(pair)
        elif heic in macs:
            files[heic] = macs[heic]
        else:
            raise Refused(f"{heic} is not there")
        if wrong := look(files[heic], pair):
            raise Refused(f"{heic}: {wrong}")
        files |= {name(design, kind, version): content for kind, content in packed(root, row, pair).items()}
    return files

