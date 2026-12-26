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
                original = name in cuts.originals(pair, mode)
                picture = inside(root, row["path"], "wallpapers" if original else "web").read_bytes()
                site.add(row["path"], picture)
                if original:
                    originals[cuts.title(row["path"])] = picture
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
    tall = [p for p in pairs if p.get("phone")]
    offered = {"master": {"for": "Original"}, "phone": {"for": "Phones"}} | {k: v for k, v in listed["cuts"].items() if k != "640"}
    # A phone shows the tall picture where there is one, and else the middle of the one for tablets. walls.js does the same.
    screen = lambda kind, cut, label: (f'<figure><div class="s {kind}">' + "".join(
        f'<img src="/{first[mode].get(cut, first[mode]["tablet"])["path"]}" alt="" data-mode="{mode}" data-cut="{cut}" loading="lazy" style="object-position:{"50% 50%" if cut == "phone" else "{}% {}%".format(*first["focus"])}">' for mode in ("light", "dark"))
        + f"</div><figcaption>{label}</figcaption></figure>")
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    cards = []
    for p in pairs:
        size = lambda name, mode: "{} x {}".format(*p[mode][name]["size"])
        rows = "".join(f'<span><b>{size(name, "light")}</b> {escape(c["for"])}</span>' + "".join(
            f'<a href="/{p[mode][name]["path"]}" download{f'="{cuts.title(p[mode][name]["path"])}"' if name == "phone" else ""} aria-label="{escape(p["title"])} for the {day}, {size(name, mode)}">{day.title()}</a>' for mode, day in (("light", "day"), ("dark", "night"))) for name, c in offered.items() if name in p["light"])
        two = "".join(f'<a href="/{p[mode]["master"]["path"]}" aria-label="{escape(p["title"])} for the {day}, over the whole screen"><img src="/{p[mode]["tablet"]["path"]}" alt="" width="1920" height="1440" loading="lazy"></a>'
                      for mode, day in (("light", "day"), ("dark", "night")))
        dots = "".join(f'<li style="background:{c}" title="{c}"><span class="sr">{c}</span></li>' for c in p["colours"])
        given = now.get("packs", {}).get(p["id"], {})     # what the newest public release has
        packs = (f'<div class="packs"><span><b>Day and night in one</b> changes with light and dark in your settings, <a href="/docs/use/#how-do-i-change-it-with-the-time-of-day" aria-label="How it works, {escape(p["title"])}">how it works</a></span>' + "".join(
            f'<a href="{escape(given[kind]["address"])}" aria-label="{escape(p["title"])} for {system}, day and night in one file, {given[kind]["size"] / 1e6:.0f} MB">{system} <small>{given[kind]["size"] / 1e6:.0f} MB</small></a>' for kind, system in (("windows", "Windows"), ("mac", "Mac"), ("gnome", "GNOME"))) + "</div>") if given else ""
        cards.append(f'<article class="design" id="{p["id"]}"><div class="two">{two}</div><div><h3>{escape(p["title"])}</h3><p>{escape(p["line"])} {escape(p["about"])}</p><ul class="dots" aria-label="Colours">{dots}</ul><div class="sizes">{rows}</div>{packs}</div></article>')
    count = number(len(pairs))
    links = "".join(f'<a href="/{first[mode].get("phone", first[mode]["tablet"])["path"]}" download="{first["id"]}-{mode}-phone.jpg" data-mode="{mode}" aria-label="{escape(first["title"])} for phones, {day.lower()}">{day}</a>' for mode, day in (("light", "Day"), ("dark", "Night")))
    phone = (f'Phone<span id="wide"{" hidden" if first.get("phone") else ""}>, the middle of the tablet picture</span>'
             f'<span id="tall"{"" if first.get("phone") else " hidden"}>, {listed["phone"][0]} x {listed["phone"][1]} {links}</span>')
    release = (f'<p id="release"><a href="{escape(now["archive"])}">Version {escape(now["version"])} of all originals</a> ({now["size"] / 1e6:.0f} MB, <time>{escape(now["date"])}</time>) never changes: '
               f'<a href="{escape(now["sums"])}">its checksums</a> (<a href="/docs/use/#how-do-i-check-a-download">how to check</a>), and <a href="{escape(now["address"])}">an archive for each design</a>.</p>') if now else ""
    few = -(-len(pairs) // 2)     # the tiles stand in one row, or in two on a phone and when they are many
    values = dict(release=release, count=count, tiles=len(pairs) if len(pairs) <= 6 else few, few=few, mode=listed["default"]["mode"], first=first["id"], first_title=escape(first["title"]), first_line=escape(first["line"]), first_dark=first["dark"]["1920"]["path"],
                  first_light=first["light"]["1920"]["path"], desk=desk(), pick=pick, cards="".join(cards), files=len(originals), master="{} x {}".format(*listed["master"]) + (" or larger" if any(p["light"]["master"]["size"] != listed["master"] for p in pairs) else ""),
                  zip=f'{len(site.files["download/impossible-wallpapers.zip"]) / 1e6:.0f}',
                  screens=screen("wide", "1920", "Monitor, 16:9") + screen("lap", "laptop", "Laptop, 16:10") + screen("tab", "tablet", "Tablet, 4:3") + screen("pho", "phone", phone),
                  phones=("A laptop and a tablet lose the sides, and so does a phone where a design has no tall picture of its own," if tall else "A laptop, a tablet and a phone lose the sides,"),
                  tall=" The tall ones for phones, at {} x {}, are originals too.".format(*listed["phone"]) if tall else "")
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
