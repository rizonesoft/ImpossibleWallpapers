#!/usr/bin/env python3
"""wallpapers.impossibleos.co, built whole from wallpapers/, web/, manifest.json, docs/ and site/: python3 tools/website.py --out build/site"""
import json
import sys
from html import escape
from io import BytesIO

from PIL import Image

import cuts
import views
from common.shell import Refused, archive, embed, inside, main

DESK = (("computer", "Computer"), ("folder_documents", "Documents"), ("recycle_bin_empty", "Recycle Bin"))
TASK = ("start", "file_explorer", "browser", "mail", "photos", "calculator", "terminal", "settings")
LIGHTS = (("light", "day"), ("dark", "night"))
OVER = '<dialog id="show" aria-label="Wallpaper over the whole screen"><div id="whole"><button class="btn" id="close" type="button" autofocus>Close</button><p id="lost" role="status" hidden>The picture could not be loaded. <button class="btn" id="more" type="button">Try again</button></p></div></dialog>'
NUMBER = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten")


def desk():
    icon = lambda name: f'<img src="/icons/{name}.png" alt="" width="96" height="96">'
    return ('<div class="shelf">' + "".join(f"<span>{icon(name)}{label}</span>" for name, label in DESK) + "</div>"
            f'<div class="win"><p>{icon("folder_documents")}Documents</p><aside>{"<i></i>" * 5}</aside><div>{"<b></b>" * 8}</div></div>'
            f'<div class="task">{"".join(map(icon, TASK))}<time>10:10</time></div>')


def monitor(p, mode):
    """The desktop with the line between day and night. desk.js moves it."""
    return (f'<div class="monitor"><div class="glass" id="glass" data-mode="{mode}" data-shows="" style="--at:50%">'
            f'<img class="night" id="night" src="/{p["dark"]["1920"]["path"]}" alt="" width="1920" height="1080"><img class="day" id="day" src="/{p["light"]["1920"]["path"]}" alt="" width="1920" height="1080">'
            f'<div class="desk day-desk" aria-hidden="true">{desk()}</div><div class="desk night-desk" aria-hidden="true">{desk()}</div>'
            '<div class="line" aria-hidden="true"><i></i></div>'
            '<label class="sr" for="at">How much of the desktop shows the day</label><input type="range" id="at" autocomplete="off" min="0" max="100" value="50" aria-valuetext="Half day, half night">'
            '</div></div>')


def filled(template, values):
    text = template.read_text()
    for name, value in values.items():
        text = text.replace("{{" + name + "}}", str(value))
    if "{{" in text:
        raise Refused(f"site/{template.name} asks for something that is not made")
    return text


def scripts(site, data, own):
    return f'<script type="application/json" id="walls">{embed(data)}</script>\n<script src="{site.stamp("desk.js")}"></script>\n<script src="{site.stamp(own)}"></script>\n'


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
    for name in ("walls.css", "desk.js", "walls.js", "design.js"):
        site.add(name, (root / "site" / name).read_bytes())
    for path in sorted((root / "site/icons").iterdir()):
        site.add(f"icons/{path.name}", path.read_bytes())
    site.add("manifest.json", (root / "manifest.json").read_bytes())
    site.add("LICENSE.txt", licence)

    first = next(p for p in pairs if p["id"] == listed["default"]["pair"])
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    pick = "".join(f'<label><input type="radio" name="design" autocomplete="off" value="{p["id"]}"{" checked" if p is first else ""}><span><img src="/{p["dark"]["640"]["path"]}" alt="" width="640" height="360">'
                   f'<img src="/{p["light"]["640"]["path"]}" alt="" width="640" height="360"></span>{escape(p["title"])}</label>' for p in pairs)
    tall = [p for p in pairs if p.get("phone")]
    # A phone shows the tall picture where there is one, and else the middle of the one for tablets. walls.js does the same.
    screen = lambda kind, cut, label: (f'<figure><div class="s {kind}">' + "".join(
        f'<img src="/{first[mode].get(cut, first[mode]["tablet"])["path"]}" alt="" data-mode="{mode}" data-cut="{cut}" loading="lazy" style="object-position:{"50% 50%" if cut == "phone" else "{}% {}%".format(*first["focus"])}">' for mode, _ in LIGHTS)
        + f"</div><figcaption>{label}</figcaption></figure>")
    halves = lambda p: "".join(f'<img src="/{p[mode]["640"]["path"]}" srcset="/{p[mode]["640"]["path"]} 640w, /{p[mode]["1920"]["path"]} 1920w" sizes="(max-width:800px) 100vw, 580px" alt="" width="640" height="360" loading="lazy">' for mode, _ in reversed(LIGHTS))
    cards = "".join(f'<article class="design" id="{p["id"]}"><a href="/{p["id"]}/"><span class="halves">{halves(p)}</span><h3>{escape(p["title"])}</h3></a><p>{escape(p["line"])}</p></article>' for p in pairs)
    count = number(len(pairs))
    links = "".join(f'<a href="/{first[mode].get("phone", first[mode]["tablet"])["path"]}" download="{first["id"]}-{mode}-phone.jpg" data-mode="{mode}" aria-label="{escape(first["title"])} for phones, {day.lower()}">{day}</a>' for mode, day in (("light", "Day"), ("dark", "Night")))
    phone = (f'Phone<span id="wide"{" hidden" if first.get("phone") else ""}>, the middle of the tablet picture</span>'
             f'<span id="tall"{"" if first.get("phone") else " hidden"}>, {listed["phone"][0]} x {listed["phone"][1]} {links}</span>')
    release = (f'<p id="release"><a href="{escape(now["archive"])}">Version {escape(now["version"])} of all originals</a> ({now["size"] / 1e6:.0f} MB, <time>{escape(now["date"])}</time>) never changes: '
               f'<a href="{escape(now["sums"])}">its checksums</a> (<a href="/docs/use/#how-do-i-check-a-download">how to check</a>), and <a href="{escape(now["address"])}">an archive for each design</a>.</p>') if now else ""
    few = -(-len(pairs) // 2)     # the tiles stand in one row, or in two on a phone and when they are many
    values = dict(release=release, count=count, tiles=len(pairs) if len(pairs) <= 6 else few, few=few, mode=listed["default"]["mode"], first=first["id"], first_title=escape(first["title"]), first_line=escape(first["line"]),
                  monitor=monitor(first, listed["default"]["mode"]), over=OVER, pick=pick, cards=cards, files=len(originals), master="{} x {}".format(*listed["master"]) + (" or larger" if any(p["light"]["master"]["size"] != listed["master"] for p in pairs) else ""),
                  zip=f'{len(site.files["download/impossible-wallpapers.zip"]) / 1e6:.0f}',
                  screens=screen("wide", "1920", "Monitor, 16:9") + screen("lap", "laptop", "Laptop, 16:10") + screen("tab", "tablet", "Tablet, 4:3") + screen("pho", "phone", phone),
                  phones=("A laptop and a tablet lose the sides, and so does a phone where a design has no tall picture of its own," if tall else "A laptop, a tablet and a phone lose the sides,"),
                  tall=" The tall ones for phones, at {} x {}, are originals too.".format(*listed["phone"]) if tall else "")
    head = f'<link rel="stylesheet" href="{site.stamp("walls.css")}">\n'
    main_ = filled(root / "site/index.html", values) + scripts(site, {p["id"]: told(p) for p in pairs}, "walls.js")
    site.page("", "Impossible Wallpapers: desktop backgrounds in pairs, for day and night",
              f"{count} original desktop wallpapers, each for the day and for the night. Try them on a desktop, see them on a phone and download them free.",
              main_, head=head, here="/")
    for n, p in enumerate(pairs):
        page(site, listed, p, pairs[n - 1], pairs[(n + 1) % len(pairs)], now.get("packs", {}).get(p["id"], {}), head)


def told(p):
    """What the scripts know of a design."""
    return {"title": p["title"], "line": p["line"], "focus": "{}% {}%".format(*p["focus"])} | {mode: {k: r["path"] for k, r in p[mode].items()} for mode, _ in LIGHTS}


def page(site, listed, p, before, after, given, head):
    """/<design>/: one design whole, with every file of it."""
    name, title = p["id"], escape(p["title"])
    if any(path.partition("/")[0] == name for path in site.files):
        raise Refused(f"{name} is a folder of the website, and cannot be a design")
    both = archive({cuts.title(p[mode]["master"]["path"]): site.files[p[mode]["master"]["path"]] for mode, _ in LIGHTS} | {"LICENSE.txt": site.files["LICENSE.txt"]})
    site.add(f"download/impossible-wallpapers-{name}.zip", both)
    size = lambda cut, mode: "{} x {}".format(*p[mode][cut]["size"])
    rows = "".join(f'<span><b>{size(cut, "light")}</b> {escape(about)}</span>' + "".join(
        f'<a href="/{p[mode][cut]["path"]}" download{f'="{cuts.title(p[mode][cut]["path"])}"' if cut == "phone" else ""} aria-label="{title} for the {day}, {size(cut, mode)}">{day.title()}</a>' for mode, day in LIGHTS)
        for cut, about in ({"master": "Original", "phone": "Phones"} | {k: v["for"] for k, v in listed["cuts"].items() if k != "640"}).items() if cut in p["light"])
    packs = (f'<div class="packs"><span><b>Day and night in one</b> changes with light and dark in your settings, <a href="/docs/use/#how-do-i-change-it-with-the-time-of-day">how it works</a></span>' + "".join(
        f'<a href="{escape(given[kind]["address"])}" aria-label="{title} for {system}, day and night in one file, {given[kind]["size"] / 1e6:.0f} MB">{system} <small>{given[kind]["size"] / 1e6:.0f} MB</small></a>' for kind, system in (("windows", "Windows"), ("mac", "Mac"), ("gnome", "GNOME"))) + "</div>") if given else ""
    phones = ""
    if p.get("phone"):
        half, clocks = "", ""
        for mode, day in LIGHTS:
            path = p[mode]["phone"]["path"]
            seen = views.clocks(Image.open(BytesIO(site.files[path])).convert("RGB"))
            half += f'<img src="/{path}" alt="" width="{p[mode]["phone"]["size"][0]}" height="{p[mode]["phone"]["size"][1]}" loading="lazy">'
            clocks += f'<span class="clock {day}" style="color:{max(seen, key=lambda colour: seen[colour][0])}" aria-hidden="true" hidden><small>Monday 7 June</small>10:10</span>'
        left, top, right, bottom = views.CLOCK
        phones = (f'<section class="band"><div class="wrap lying"><div><h2>On a phone</h2><p>The tall picture, by day at the left and by night at the right. The upper part is quiet, so the clock can be read.</p><button class="btn" id="clock" type="button">Show the clock</button></div>'
                  f'<div class="phones" style="--left:{left}%;--top:{top}%;--wide:{right - left}%;--high:{bottom - top}%">' + "".join(f'<figure><div class="s pho" style="aspect-ratio:{wide}/{high}">{half}{clocks}</div><figcaption>{wide} x {high}</figcaption></figure>' for wide, high in views.PHONES)
                  + '</div></div></section>')
    near = "".join(f'<a href="/{o["id"]}/" rel="{rel}" aria-label="{word} design, {escape(o["title"])}">{text.format(escape(o["title"]))}</a>' for o, rel, word, text in ((before, "prev", "Previous", "<i>&larr;</i> {}"), (after, "next", "Next", "{} <i>&rarr;</i>")))
    values = dict(title=title, line=escape(p["line"]), about=escape(p["about"]), near=near, monitor=monitor(p, listed["default"]["mode"]), over=OVER, size=size("master", "light"), light=p["light"]["master"]["path"], dark=p["dark"]["master"]["path"],
                  zip=f"download/impossible-wallpapers-{name}.zip", heavy=f"{len(both) / 1e6:.0f}", dots="".join(f'<li style="background:{c}" title="{c}"><span class="sr">{c}</span></li>' for c in p["colours"]), phones=phones, rows=rows, packs=packs)
    files = [[*p["light"][cut]["size"], cut] for cut in p["light"] if cut != "640"]
    heavy = {mode: {cut: f'{len(site.files[row["path"]]) / 1e6:.1f}' for cut, row in p[mode].items() if cut != "640"} for mode, _ in LIGHTS}
    shown = p[listed["default"]["mode"]]["1920"]
    site.page(f"{name}/", f"{p['title']}: a free wallpaper for the day and for the night", f"{p['line']} A pair of free desktop wallpapers in light and dark, up to {size('master', 'light')}, for Windows, Mac, Linux and phones.",
              filled(site.root / "site/design.html", values | {f"{mode}_mb": heavy[mode]["master"] for mode, _ in LIGHTS}) + scripts(site, {name: told(p) | {"files": files, "heavy": heavy}}, "design.js"), head=head, here="/",
              picture=(shown["path"], *shown["size"], f"{p['title']}, a desktop wallpaper. {p['line']}"))


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
