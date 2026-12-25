#!/usr/bin/env python3
"""See tools/common/readme.py. Here: what this repository counts, and the table of all designs."""
import json
import sys

import cuts
from common.readme import main
from common.shell import ROOT, Refused


def own():
    now, m = json.loads((ROOT / "release.json").read_bytes()), cuts.read()     # now: {} before the first release
    pairs, size, home = m["pairs"], "{} x {}".format(*m["master"]), "https://wallpapers.impossibleos.co/"
    size += " or larger" if any(p["light"]["master"].get("size", m["master"]) != m["master"] for p in pairs) else ""
    tall = sum(bool(p.get("phone")) for p in pairs)
    also = f" {tall} of them {'has' if tall == 1 else 'have'} tall pictures for phones as well, at {m['phone'][0]} x {m['phone'][1]}." if tall else ""
    title = next(p["title"] for p in pairs if p["id"] == m["default"]["pair"])
    # Links by number keep a row of the table short enough to read in the file.
    rows = "\n".join(f'| [{p["title"]}][{n}]<br>{p["line"]} | ![{p["title"]}, day][{n}d] | ![{p["title"]}, night][{n}n] |' for n, p in enumerate(pairs, 1))
    links = "\n".join(f'[{n}]: {home}#{p["id"]}\n[{n}d]: {p["light"]["640"]["path"]}\n[{n}n]: {p["dark"]["640"]["path"]}' for n, p in enumerate(pairs, 1))
    return {"badges": [["Designs", len(pairs), home], ["Pictures", (len(pairs) + tall) * 2, home], ["Originals", size, "docs/quality.md"]],
            "counts": f"**{len(pairs)} designs, {(len(pairs) + tall) * 2} pictures.** Every {"wide " if tall else ""}original has {size.replace("larger", "more")} pixels.{also} The default is {title}, {m['default']['mode']}.",
            "release": f"**Newest release:** [{now['version']}]({now['archive']}) of {now['date']}, all originals in one ZIP ({now['size'] / 1e6:.0f} MB), with [checksums]({now['sums']}) ([how to check](docs/use.md#how-do-i-check-a-download)) and [an archive for each design]({now['address']}). [What changed](CHANGELOG.md)" if now else "",
            "designs": f"| Design | Day | Night |\n| --- | --- | --- |\n{rows}\n\n{links}"}


if __name__ == "__main__":
    try:
        sys.exit(main(own()))
    except (Refused, OSError) as error:
        sys.exit(f"refused: {error}")
