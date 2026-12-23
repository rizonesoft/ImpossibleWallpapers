#!/usr/bin/env python3
"""See tools/common/readme.py. Here: what this repository counts, and the table of all designs."""
import json
import sys

from common.readme import main
from common.shell import ROOT


def own():
    m = json.loads((ROOT / "manifest.json").read_bytes())
    pairs, size, home = m["pairs"], "{} x {}".format(*m["master"]), "https://wallpapers.impossibleos.co/"
    title = next(p["title"] for p in pairs if p["id"] == m["default"]["pair"])
    picture = lambda p, mode: f'<img src="{p[mode]["640"]["path"]}" width="320" alt="{p["title"]}, {mode}">'
    rows = "\n".join(f'| **[{p["title"]}]({home}#{p["id"]})**<br>{p["line"]} | {picture(p, "light")} | {picture(p, "dark")} |' for p in pairs)
    return {"badges": [["Designs", len(pairs), home], ["Pictures", len(pairs) * 2, home], ["Originals", size, "docs/quality.md"]],
            "counts": f"**{len(pairs)} designs, {len(pairs) * 2} pictures.** Every original is {size} pixels. The default is {title}, {m['default']['mode']}.",
            "designs": f"| Design | Day | Night |\n| --- | --- | --- |\n{rows}"}


if __name__ == "__main__":
    sys.exit(main(own()))
