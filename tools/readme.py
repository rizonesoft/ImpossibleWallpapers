#!/usr/bin/env python3
"""See tools/common/readme.py. Here: what this repository counts, the table of all designs, and the one of the labels in docs/quality.md."""
import json
import sys

import cuts
from common.readme import main, renew
from common.shell import ROOT, Refused


def own():
    now, m = json.loads((ROOT / "release.json").read_bytes()), cuts.read()     # now: {} before the first release
    pairs, size, home = m["pairs"], "{} x {}".format(*m["master"]), "https://wallpapers.impossibleos.co/"
    title = next(p["title"] for p in pairs if p["id"] == m["default"]["pair"])
    # Links by number keep a row of the table short enough to read in the file.
    rows = "\n".join(f'| [{p["title"]}][{n}]<br>{p["line"]} | ![{p["title"]}, day][{n}d] | ![{p["title"]}, night][{n}n] |' for n, p in enumerate(pairs, 1))
    links = "\n".join(f'[{n}]: {home}#{p["id"]}\n[{n}d]: {p["light"]["640"]["path"]}\n[{n}n]: {p["dark"]["640"]["path"]}' for n, p in enumerate(pairs, 1))
    return {"badges": [["Designs", len(pairs), home], ["Pictures", len(pairs) * 2, home], ["Originals", size, "docs/quality.md"]],
            "counts": f"**{len(pairs)} designs, {len(pairs) * 2} pictures.** Every original is {size} pixels. The default is {title}, {m['default']['mode']}.",
            "release": f"**Newest release:** [{now['version']}]({now['archive']}) of {now['date']}, all originals in one ZIP ({now['size'] / 1e6:.0f} MB), with [checksums]({now['sums']}) ([how to check](docs/use.md#how-do-i-check-a-download)) and [an archive for each design]({now['address']}). [What changed](CHANGELOG.md)" if now else "",
            "designs": f"| Design | Day | Night |\n| --- | --- | --- |\n{rows}\n\n{links}"}


def quality(write):
    """The labels that tools/views.py measured, in docs/quality.md."""
    path, rows = ROOT / "docs/quality.md", []
    for pair in cuts.read(ROOT)["pairs"]:
        for mode, day in (("light", "day"), ("dark", "night")):
            label = cuts.label(pair, mode)
            rows.append(f"| {pair['title']}, {day} | `{label['colour']}` | {label['contrast']}:1 |")
    old = path.read_text()
    new = renew(old, {"labels": "| Picture | Label | Lowest contrast |\n| --- | --- | --- |\n" + "\n".join(rows)})
    if new != old and write:
        cuts.place(path, lambda beside: beside.write_text(new))
    elif new != old:
        print("docs/quality.md is out of date: python3 tools/readme.py --write", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(own()) | quality("--write" in sys.argv))
    except (Refused, OSError) as error:
        sys.exit(f"refused: {error}")
