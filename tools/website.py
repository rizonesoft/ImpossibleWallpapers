#!/usr/bin/env python3
"""wallpapers.impossibleos.co, built whole from wallpapers/, web/, manifest.json, docs/ and site/: python3 tools/website.py --out build/site"""
import json
import re
import sys
from html import escape

from common.shell import Refused, archive, digest, embed, inside, main, slug

DESK = (("computer", "Computer"), ("folder_documents", "Documents"), ("recycle_bin_empty", "Recycle Bin"))
TASK = ("start", "file_explorer", "browser", "mail", "photos", "calculator", "terminal", "settings")
NUMBER = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten")


def desk():
    icon = lambda name: f'<img src="/icons/{name}.png" alt="" width="96" height="96">'
    return ('<div class="shelf">' + "".join(f"<span>{icon(name)}{label}</span>" for name, label in DESK) + "</div>"
            f'<div class="win"><p>{icon("folder_documents")}Documents</p><aside>{"<i></i>" * 5}</aside><div>{"<b></b>" * 8}</div></div>'
            f'<div class="task">{"".join(map(icon, TASK))}<time>10:10</time></div>')


def build(site):
    root = site.root
    listed = json.loads((root / "manifest.json").read_bytes())
    licence, pairs, originals = (root / "LICENSE").read_bytes(), listed["pairs"], {}
    for pair in pairs:
        slug(pair["id"])
        if not all(re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in pair["colours"]) or not all(type(v) in (int, float) and 0 <= v <= 100 for v in pair["focus"]):
            raise Refused(f"{pair['id']}: a colour is not #RRGGBB, or its focus is not two numbers from 0 to 100")
        for mode in ("light", "dark"):
            for name, row in pair[mode].items():
                picture = inside(root, row["path"], "wallpapers" if name == "master" else "web").read_bytes()
                if digest(picture) != row["sha256"]:
                    raise Refused(f"{row['path']} is not the picture of manifest.json")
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
    pick = "".join(f'<label><input type="radio" name="design" value="{p["id"]}"{" checked" if p is first else ""}><span><img src="/{p["dark"]["640"]["path"]}" alt="" width="640" height="360">'
                   f'<img src="/{p["light"]["640"]["path"]}" alt="" width="640" height="360"></span>{escape(p["title"])}</label>' for p in pairs)
    cuts = {"master": {"size": listed["master"], "for": "Original"}} | {k: v for k, v in listed["cuts"].items() if k != "640"}
    screen = lambda kind, cut, label: (f'<figure><div class="s {kind}">' + "".join(
        f'<img src="/{first[mode][cut]["path"]}" alt="" data-mode="{mode}" data-cut="{cut}" loading="lazy" style="object-position:{first["focus"][0]}% {first["focus"][1]}%">' for mode in ("light", "dark"))
        + f"</div><figcaption>{label}</figcaption></figure>")
    cards = []
    for p in pairs:
        rows = "".join(f'<span><b>{c["size"][0]} x {c["size"][1]}</b> {escape(c["for"])}</span>' + "".join(
            f'<a href="/{p[mode][name]["path"]}" download aria-label="{escape(p["title"])} for the {day}, {c["size"][0]} x {c["size"][1]}">{day.title()}</a>' for mode, day in (("light", "day"), ("dark", "night"))) for name, c in cuts.items())
        two = "".join(f'<button type="button" data-src="/{p[mode]["master"]["path"]}" aria-label="{escape(p["title"])} for the {day}, over the whole screen"><img src="/{p[mode]["tablet"]["path"]}" alt="" width="1920" height="1440" loading="lazy"></button>'
                      for mode, day in (("light", "day"), ("dark", "night")))
        dots = "".join(f'<i style="background:{c}" title="{c}"></i>' for c in p["colours"])
        cards.append(f'<article class="design" id="{p["id"]}"><div class="two">{two}</div><div><h3>{escape(p["title"])}</h3><p>{escape(p["line"])} {escape(p["about"])}</p><div class="dots" aria-hidden="true">{dots}</div><div class="sizes">{rows}</div></div></article>')
    values = dict(count=NUMBER[len(pairs)], first=first["id"], first_title=escape(first["title"]), first_line=escape(first["line"]), first_dark=first["dark"]["1920"]["path"],
                  first_light=first["light"]["1920"]["path"], desk=desk(), pick=pick, cards="".join(cards), files=len(originals), master="{} x {}".format(*listed["master"]),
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
              f"{NUMBER[len(pairs)]} original desktop wallpapers, each for the day and for the night. Try them on a desktop, see them on a phone and download them free.",
              main_, head=f'<link rel="stylesheet" href="{site.stamp("walls.css")}">\n', here="/")


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
