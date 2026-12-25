#!/usr/bin/env python3
"""wallpapers.impossibleos.co, built whole from wallpapers/, web/, manifest.json, docs/ and site/: python3 tools/website.py --out build/site"""
import json
import sys
from html import escape

import cuts
from common.shell import Refused, archive, embed, inside, main

DESK = (("computer", "Computer"), ("folder_documents", "Documents"), ("recycle_bin_empty", "Recycle Bin"))
TASK = ("start", "file_explorer", "browser", "mail", "photos", "calculator", "terminal", "settings")
NUMBER = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten")


def desk():
    icon = lambda name: f'<img src="/icons/{name}.png" alt="" width="96" height="96">'
    return ('<div class="shelf">' + "".join(f"<span>{icon(name)}{label}</span>" for name, label in DESK) + "</div>"
            f'<div class="win"><p>{icon("folder_documents")}Documents</p><aside>{"<i></i>" * 5}</aside><div>{"<b></b>" * 8}</div></div>'
            f'<div class="task">{"".join(map(icon, TASK))}<time>10:10</time></div>')


def number(count):
    return NUMBER[count] if count < len(NUMBER) else str(count)


def build(site):
    root = site.root
    listed = cuts.read(root)
    if found := cuts.faults(listed, root):
        raise Refused("; ".join(found[:20]))
    licence, pairs, originals = (root / "LICENSE").read_bytes(), listed["pairs"], {}
    for pair in pairs:
        for mode in ("light", "dark"):
            for name, row in pair[mode].items():
                picture = inside(root, row["path"], "wallpapers" if name == "master" else "web").read_bytes()
                site.add(row["path"], picture)
                if name == "master":
                    originals[row["path"].rpartition("/")[2]] = picture
    site.add("download/impossible-wallpapers.zip", archive(originals | {"LICENSE.txt": licence}))
    for name in ("walls.css", "walls.js"):
        site.add(name, (root / "site" / name).read_bytes())
    for path in sorted((root / "site/icons").iterdir()):
        site.add(f"icons/{path.name}", path.read_bytes())
    site.add("manifest.json", (root / "manifest.json").read_bytes())
    site.add("LICENSE.txt", licence)

    first = next(p for p in pairs if p["id"] == listed["default"]["pair"])
    pick = "".join(f'<label><input type="radio" name="design" autocomplete="off" value="{p["id"]}"{" checked" if p is first else ""}><span><img src="/{p["dark"]["640"]["path"]}" alt="" width="640" height="360">'
                   f'<img src="/{p["light"]["640"]["path"]}" alt="" width="640" height="360"></span>{escape(p["title"])}</label>' for p in pairs)
    offered = {"master": {"for": "Original"}} | {k: v for k, v in listed["cuts"].items() if k != "640"}
    screen = lambda kind, cut, label: (f'<figure><div class="s {kind}">' + "".join(
        f'<img src="/{first[mode][cut]["path"]}" alt="" data-mode="{mode}" data-cut="{cut}" loading="lazy" style="object-position:{first["focus"][0]}% {first["focus"][1]}%">' for mode in ("light", "dark"))
        + f"</div><figcaption>{label}</figcaption></figure>")
    cards = []
    for p in pairs:
        size = lambda name, mode: "{} x {}".format(*p[mode][name]["size"])
        rows = "".join(f'<span><b>{size(name, "light")}</b> {escape(c["for"])}</span>' + "".join(
            f'<a href="/{p[mode][name]["path"]}" download aria-label="{escape(p["title"])} for the {day}, {size(name, mode)}">{day.title()}</a>' for mode, day in (("light", "day"), ("dark", "night"))) for name, c in offered.items() if name in p["light"])
        two = "".join(f'<a href="/{p[mode]["master"]["path"]}" aria-label="{escape(p["title"])} for the {day}, over the whole screen"><img src="/{p[mode]["tablet"]["path"]}" alt="" width="1920" height="1440" loading="lazy"></a>'
                      for mode, day in (("light", "day"), ("dark", "night")))
        dots = "".join(f'<li style="background:{c}" title="{c}"><span class="sr">{c}</span></li>' for c in p["colours"])
        cards.append(f'<article class="design" id="{p["id"]}"><div class="two">{two}</div><div><h3>{escape(p["title"])}</h3><p>{escape(p["line"])} {escape(p["about"])}</p><ul class="dots" aria-label="Colours">{dots}</ul><div class="sizes">{rows}</div></div></article>')
    count = number(len(pairs))
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    release = (f'<p id="release"><a href="{escape(now["archive"])}">Version {escape(now["version"])} of all originals</a> ({now["size"] / 1e6:.0f} MB, <time>{escape(now["date"])}</time>) never changes: '
               f'<a href="{escape(now["sums"])}">its checksums</a> (<a href="/docs/use/#how-do-i-check-a-download">how to check</a>), and <a href="{escape(now["address"])}">an archive for each design</a>.</p>') if now else ""
    values = dict(release=release, count=count, mode=listed["default"]["mode"], first=first["id"], first_title=escape(first["title"]), first_line=escape(first["line"]), first_dark=first["dark"]["1920"]["path"],
                  first_light=first["light"]["1920"]["path"], desk=desk(), pick=pick, cards="".join(cards), files=len(originals), master="{} x {}".format(*listed["master"]) + (" or larger" if any(p["light"]["master"]["size"] != listed["master"] for p in pairs) else ""),
                  zip=f'{len(site.files["download/impossible-wallpapers.zip"]) / 1e6:.0f}',
                  screens=screen("wide", "1920", "Monitor, 16:9") + screen("lap", "laptop", "Laptop, 16:10") + screen("tab", "tablet", "Tablet, 4:3") + screen("pho", "tablet", "Phone"))
    main_ = (root / "site/index.html").read_text()
    for name, value in values.items():
        main_ = main_.replace("{{" + name + "}}", str(value))
    if "{{" in main_:
        raise Refused("site/index.html asks for something that is not made")
    data = {p["id"]: {"title": p["title"], "line": p["line"], "focus": "{}% {}%".format(*p["focus"])} | {mode: {k: r["path"] for k, r in p[mode].items()} for mode in ("light", "dark")} for p in pairs}
    main_ += f'<script type="application/json" id="walls">{embed(data)}</script>\n<script src="{site.stamp("walls.js")}"></script>\n'
    site.page("", "Impossible Wallpapers: desktop backgrounds in pairs, for day and night",
              f"{count} original desktop wallpapers, each for the day and for the night. Try them on a desktop, see them on a phone and download them free.",
              main_, head=f'<link rel="stylesheet" href="{site.stamp("walls.css")}">\n', here="/")


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
