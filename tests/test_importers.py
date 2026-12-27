"""tools/importers.py with a small GitHub of its own: what each repository holds is said here, and every question is answered from it."""
import contextlib
import copy
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import importers  # noqa: E402
from common import drift, shell  # noqa: E402

US, LIST = "rizonesoft/ImpossibleWallpapers", f"https://raw.githubusercontent.com/{drift.SDK}/main/site/family.json"
API, RAW = "https://api.github.com/repos/", "https://raw.githubusercontent.com/"
name = lambda n: f"{n:040x}"  # noqa: E731
day = lambda n: f"2026-12-{n % 28 + 1:02}"  # noqa: E731
PAIR = {"wallpapers/silk-dark.jpg": b"dark 1", "wallpapers/silk-light.jpg": b"light 1", "web/silk-dark-1920.jpg": b"small dark", "web/silk-light-1920.jpg": b"small light"}


def row(consumer, source, to, **more):
    return {"kind": "copy", "owner": "ImpossibleWallpapers", "from": source, "consumer": f"Impossible{consumer}", "to": to} | more


class World:
    """commits: every state of main here, the oldest first, as {path: bytes}. theirs: what each importer has."""
    def __init__(self):
        second = PAIR | {"wallpapers/vesper-dark.jpg": b"dark 2", "wallpapers/vesper-light.jpg": b"light 2"}
        third = second | {"wallpapers/vesper-dark.jpg": b"dark 3"}
        self.commits = [PAIR, second, third, third | {"README.md": b"only words"}]
        self.branch = {name(9999): PAIR}     # not on main
        old = {k: v for k, v in PAIR.items() if k.startswith("wallpapers/")}
        self.pin = {"wallpapers": {"repository": US, "commit": name(1), "files": {k: shell.digest(v) for k, v in old.items()}}}
        self.theirs = {"ImpossibleBrand": {k: v for k, v in second.items() if k.startswith("wallpapers/")},
                       "ImpossibleIcons": {"site/dark.jpg": b"small dark", "site/light.jpg": b"small light"},
                       "ImpossibleFonts": {"inputs.json": None}}
        self.rows = [row("Brand", "wallpapers", "wallpapers"), row("Icons", "web/silk-dark-1920.jpg", "site/dark.jpg"), row("Icons", "web/silk-light-1920.jpg", "site/light.jpg"),
                     row("Fonts", "wallpapers", "inputs.json", kind="pin", key=["wallpapers", "commit"], proof="tests.yml"),
                     {"kind": "live", "owner": "ImpossibleWallpapers", "consumer": "ImpossibleWallpapers", "to": "https://wallpapers.impossibleos.co/", "record": True},
                     {"kind": "copy", "owner": "ImpossibleIcons", "from": "a.png", "consumer": "ImpossibleBrand", "to": "b.png"}]
        self.links, self.instead, self.asked, self.page = {}, {}, [], 100

    def state(self, commit):
        return self.branch.get(commit) or self.commits[int(commit, 16) - 1]

    def listed(self, files, commit, links=()):
        return {"sha": commit, "truncated": False, "tree": [{"path": "wallpapers", "mode": "040000", "type": "tree", "sha": name(7)}] * any(k.startswith("wallpapers/") for k in files)
                + [{"path": k, "mode": "120000" if k in links else "100644", "type": "blob", "sha": drift.blob(v)} for k, v in sorted(files.items())]}

    def get(self, address, *_, **__):
        self.asked.append(address)
        for part, answer in self.instead.items():
            if part in address:
                if isinstance(answer, Exception):
                    raise answer
                return answer
        said = self.answer(address)
        return said if said is None or isinstance(said, bytes) else json.dumps(said).encode()

    def answer(self, address):
        if address == LIST:
            return {"rows": self.rows}
        theirs = {repo: files | ({"inputs.json": json.dumps(self.pin).encode()} if "inputs.json" in files else {}) for repo, files in self.theirs.items()}
        newest = name(len(self.commits))
        if found := re.fullmatch(rf"{RAW}rizonesoft/(\w+)/(\w+)/(.+)", address):
            return self.state(found[2]).get(found[3]) if found[1] == "ImpossibleWallpapers" else theirs[found[1]].get(found[3])
        if found := re.fullmatch(rf"{API}rizonesoft/(\w+)/git/trees/(\w+)\?recursive=1", address):
            if found[1] != "ImpossibleWallpapers":
                return self.listed(theirs[found[1]], name(50), self.links)
            commit = newest if found[2] == "main" else found[2]
            return self.listed(self.state(commit), commit)
        if found := re.fullmatch(rf"{API}{US}/compare/(\w+)\.\.\.(\w+)\?per_page=1&page=2", address):
            assert found[2] == newest
            return {"status": "diverged" if found[1] in self.branch else "identical" if found[1] == newest else "ahead"}
        entry = lambda n: {"sha": n, "commit": {"committer": {"date": f"{day(int(n, 16))}T10:00:00Z"}}}  # noqa: E731
        if found := re.fullmatch(rf"{API}{US}/commits\?sha=(\w+)&per_page=1", address):
            return [entry(found[1])] if found[1] in self.branch or 0 < int(found[1], 16) <= len(self.commits) else None
        found = re.fullmatch(rf"{API}{US}/commits\?sha=(\w+)&path=([^&]+)&per_page=(1|100)(?:&page=(\d+))?", address)
        changed = [n for n in range(int(found[1], 16), 0, -1) if importers.part(self.commits[n - 1], found[2]) != (importers.part(self.commits[n - 2], found[2]) if n > 1 else {})]
        size, page = int(found[3]), int(found[4] or 1)
        return [entry(name(n)) for n in changed][size * (page - 1):size * page]


class Importers(unittest.TestCase):
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root, self.world = Path(place.name), World()
        (self.root / "docs").mkdir()
        shutil.copy(ROOT / "family.json", self.root)
        shutil.copy(ROOT / "LICENSE", self.root)
        self.page = self.root / "docs/who-uses-them.md"

    def run_(self, *words, world=None):
        """(exit code, what it printed)"""
        with mock.patch.object(drift, "get", (world or self.world).get), mock.patch.object(importers, "ROOT", self.root), mock.patch.object(importers, "facts", lambda *_: shell.facts(self.root)), \
                mock.patch.object(sys, "argv", ["importers.py", *words]), mock.patch("sys.stdout", io.StringIO()) as out:
            return importers.main(), out.getvalue()

    def fault(self, change, *said):
        """This change of the world is a fault that names the importer, and the page stays as it is."""
        world = copy.deepcopy(self.world)
        change(world)
        before = self.page.read_bytes() if self.page.exists() else None
        for words in ((), ("--write",)):
            code, out = self.run_(*words, world=world)
            self.assertEqual(code, 1, out)
            for word in said:
                self.assertIn(word, out)
            self.assertEqual(self.page.read_bytes() if self.page.exists() else None, before)
        return out

    def test_each_row_stands_on_the_page_with_the_commit_it_has(self):
        self.assertEqual(self.run_()[0], 1)
        self.assertEqual(self.run_("--write"), (0, ""))
        text, stamp = self.page.read_text(), self.page.stat().st_mtime_ns
        links = dict(re.findall(r"(?m)^\[(\w+)\]: (\S+)$", text))
        table = [[cell.strip() for cell in line.strip("|").split("|")] for line in text.splitlines() if re.match(r"\| \[", line)]
        table = [[line[n] for n in (0, 2, 3, 4, 1)] for line in table]     # who, what, commit, day, behind
        home = f"https://github.com/{US}"
        seen = [(*(re.fullmatch(r"\[`?(.+?)`?\]\[(\w+)\]", cell).groups() for cell in line[:3]), line[3], line[4]) for line in table]
        self.assertEqual([(who[0], what[0], links[what[1]], commit[0], links[commit[1]], date, late) for who, what, commit, date, late in seen], [
            ("Impossible Brand", "wallpapers", "https://github.com/rizonesoft/ImpossibleBrand/tree/main/wallpapers", name(2)[:7], f"{home}/commit/{name(2)}", day(2), "[1 change](#1-impossible-brand)"),
            ("Impossible Fonts", "wallpapers/silk-dark.jpg", "https://github.com/rizonesoft/ImpossibleFonts/blob/main/inputs.json", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Fonts", "wallpapers/silk-light.jpg", "https://github.com/rizonesoft/ImpossibleFonts/blob/main/inputs.json", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Icons", "web/silk-dark-1920.jpg", "https://github.com/rizonesoft/ImpossibleIcons/blob/main/site/dark.jpg", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Icons", "web/silk-light-1920.jpg", "https://github.com/rizonesoft/ImpossibleIcons/blob/main/site/light.jpg", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest")])
        self.assertEqual({links[who[1]] for who, *_ in seen}, {f"https://{word}.impossibleos.co/" for word in ("brand", "fonts", "icons")})
        self.assertIn(f"\n## What is new since then?\n\n### 1. Impossible Brand\n\n`wallpapers` changed in [`{name(3)[:7]}`]({home}/commit/{name(3)}) of {day(3)}.\n\n## ", text)
        self.assertIn(f"({home}/actions/workflows/drift.yml)", text)
        self.assertEqual(max(map(len, (line for line in text.splitlines() if line.startswith("|")))) <= 120, True)
        self.assertLess(len(self.world.asked) / 2, 30)     # GitHub answers 60 an hour without a token
        self.assertEqual((self.run_(), self.run_("--write"), self.page.stat().st_mtime_ns), ((0, ""), (0, ""), stamp))
        # A commit of other files, the page itself among them, changes nothing.
        self.world.commits.append(self.world.commits[-1] | {"docs/who-uses-them.md": self.page.read_bytes()})
        self.assertEqual(self.run_(), (0, ""))
        # Two changes later the page of today is the page of yesterday.
        self.world.commits += [self.world.commits[-1] | {"wallpapers/silk-dark.jpg": b"new"}, self.world.commits[-1] | {"wallpapers/silk-dark.jpg": b"newer"}]
        self.assertEqual(self.run_()[0], 1)
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertEqual(re.findall(r"\[(\d+ changes?)\]", self.page.read_text()), ["3 changes", "2 changes"])
        self.assertEqual((re.findall(r"changes\]\((#[^)]+)\)", self.page.read_text()), re.findall(r"(?m)^### (.+)$", self.page.read_text())), (["#1-impossible-brand", "#2-impossible-fonts"], ["1. Impossible Brand", "2. Impossible Fonts"]))
        self.assertEqual([re.findall(r"\[`(\w+)`\]", line) for line in self.page.read_text().splitlines() if " changed in " in line], [[name(n)[:7] for n in (7, 6, 3)], [name(n)[:7] for n in (7, 6)]])

    def test_a_copy_that_is_no_commit_here_is_named_with_its_file(self):
        self.run_("--write")
        icons, brand = (lambda w: w.theirs["ImpossibleIcons"]), (lambda w: w.theirs["ImpossibleBrand"])
        self.fault(lambda w: icons(w).update({"site/light.jpg": b"retouched"}), "ImpossibleIcons: web/silk-light-1920.jpg was changed", name(1)[:7])
        self.fault(lambda w: icons(w).pop("site/light.jpg"), "ImpossibleIcons: site/light.jpg is not there")
        self.fault(lambda w: brand(w).update({"wallpapers/silk-dark.jpg": b"retouched"}), "ImpossibleBrand: silk-dark.jpg was changed", name(2)[:7])
        self.fault(lambda w: brand(w).pop("wallpapers/vesper-dark.jpg"), "ImpossibleBrand: vesper-dark.jpg is missing")
        self.fault(lambda w: brand(w).update({"wallpapers/own.jpg": b"own"}), "ImpossibleBrand: own.jpg is not from here")
        self.fault(lambda w: w.links.update({"site/light.jpg": True}), "ImpossibleIcons: site/light.jpg is a link")
        self.fault(lambda w: w.links.update({"inputs.json": True}), "ImpossibleFonts: inputs.json is a link")
        self.fault(lambda w: w.links.update({"wallpapers/silk-dark.jpg": True}), "ImpossibleBrand: wallpapers/silk-dark.jpg is a link")
        out = self.fault(lambda w: (icons(w).update({"site/light.jpg": b"1"}), brand(w).update({"wallpapers/own.jpg": b"own"})), "ImpossibleIcons", "ImpossibleBrand")
        self.assertEqual(out.count("\n"), 2)     # each has its own line, and one light alone is not said again

    def test_a_row_of_the_list_that_is_not_right_is_named(self):
        self.run_("--write")
        icons = self.world.rows[1]
        for change, said in ((lambda r: r.update({"from": "web/gone.jpg"}), "web/gone.jpg is not here"), (lambda r: r.update(kind="made"), "'made'"), (lambda r: r.update(kind=["copy"]), "its kind is"),
                             (lambda r: r.update(turns=True), "'turns' is not known here"), (lambda r: r.update(part=1), "part is true"), (lambda r: r.update(review="x"), "review is true"), (lambda r: r.update(but=["a.jpg"]), "but names no files"), (lambda r: r.update(part=True, but=["../a"]), "but names no files"), (lambda r: r.pop("to"), "'to' is missing"), (lambda r: r.update(to="../x"), "to is no path"), (lambda r: r.update(to="/x"), "to is no path"),
                             (lambda r: r.update({"from": 7}), "from is no path"), (lambda r: r.update(consumer="Strangers"), "Strangers: "), (lambda r: r.update(consumer="](x)"), "a row: "), (lambda r: r.update(consumer=None), "a row: ")):
            with self.subTest(said=said):
                self.fault(lambda w: change(w.rows[1]), said)
        self.fault(lambda w: w.rows[3].update(key="commit"), "ImpossibleFonts", "key is no list of names")
        self.fault(lambda w: w.rows[3].update(key=["", "commit"]), "ImpossibleFonts", "key is no list of names")
        self.fault(lambda w: w.rows[3].update(proof="a b.yml"), "ImpossibleFonts", "proof is no workflow")
        self.fault(lambda w: (w.rows.append(icons | {"to": "site/Dark.jpg"}), w.theirs["ImpossibleIcons"].update({"site/Dark.jpg": b"small dark"})), "ImpossibleIcons: two rows")
        self.fault(lambda w: w.rows.append(dict(icons)), "ImpossibleIcons: two rows", "site/dark.jpg")
        self.fault(lambda w: w.rows.append(icons | {"from": "web/silk-light-1920.jpg"}), "ImpossibleIcons: two rows", "site/dark.jpg")
        self.fault(lambda w: w.rows.pop(2), "ImpossibleIcons: it has web/silk-dark-1920.jpg and not web/silk-light-1920.jpg")

    def test_a_folder_with_some_of_the_files_is_compared_with_those(self):
        """part and but, as Impossible SDK has them."""
        brand = self.world.theirs["ImpossibleBrand"]
        self.world.rows[0].update(part=True, but=["own.jpg"])
        brand.update({"wallpapers/own.jpg": b"own"})
        del brand["wallpapers/silk-dark.jpg"], brand["wallpapers/silk-light.jpg"]
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertIn(f"[`{name(2)[:7]}`]", self.page.read_text())
        self.assertIn(f"`wallpapers` changed in [`{name(3)[:7]}`]", self.page.read_text())
        # Changes of the others count for nobody, and one of these counts.
        older = self.page.read_text()
        self.world.commits += [self.world.commits[-1] | {"wallpapers/silk-dark.jpg": b"new"}, self.world.commits[-1] | {"wallpapers/lumen-dark.jpg": b"1", "wallpapers/lumen-light.jpg": b"2"}]
        self.world.rows, rows = [self.world.rows[0]], self.world.rows
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertEqual(re.findall(r"\[(\d+ changes?)\]", self.page.read_text()), ["1 change"])
        self.world.commits.append(self.world.commits[-1] | {"wallpapers/vesper-light.jpg": b"new"})
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertIn(f"`wallpapers` changed in [`{name(7)[:7]}`]", self.page.read_text())
        self.assertEqual(re.findall(r"\[(\d+ changes?)\]", self.page.read_text()), ["2 changes"])
        self.world.rows, self.world.commits = rows, self.world.commits[:4]
        self.assertEqual((self.run_("--write"), self.page.read_text()), ((0, ""), older))
        self.fault(lambda w: w.theirs["ImpossibleBrand"].pop("wallpapers/vesper-light.jpg"), "ImpossibleBrand: it has wallpapers/vesper-dark.jpg and not wallpapers/vesper-light.jpg")
        self.fault(lambda w: w.theirs["ImpossibleBrand"].update({"wallpapers/other.jpg": b""}), "other.jpg is not from here")
        # A folder that is whole and has one light alone, because the commit has: a design is a pair there too.
        def alone(world):
            world.commits[1].pop("wallpapers/vesper-light.jpg")
            world.theirs["ImpossibleBrand"] = {k: v for k, v in world.commits[1].items() if k.startswith("wallpapers/")}
            world.rows[0] = row("Brand", "wallpapers", "wallpapers")
        self.fault(alone, "ImpossibleBrand: it has wallpapers/vesper-dark.jpg and not wallpapers/vesper-light.jpg")

    def test_a_link_in_an_older_commit_equals_no_file(self):
        """Git keeps a link as a blob of its target, so its digest can be the one of a file."""
        real = self.world.listed
        self.world.listed = lambda files, commit, links=(): real(files, commit, ("web/silk-light-1920.jpg", "wallpapers/silk-light.jpg") if commit == name(1) else links)
        with mock.patch.object(copy, "deepcopy", lambda world: world):
            out = self.fault(lambda w: None, "ImpossibleIcons: web/silk-light-1920.jpg was changed", f"ImpossibleFonts: wallpapers/silk-light.jpg is not in {name(1)[:7]}")
        self.assertEqual(out.count("\n"), 2)

    def test_a_design_that_was_changed_back_leaves_a_pin_behind(self):
        """The bytes are the newest again, and the commit the pin names is still two changes old."""
        now = self.world.commits[-1]
        self.world.commits += [now | {"wallpapers/silk-dark.jpg": b"other"}, now]
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertRegex(self.page.read_text(), rf"(?m)^\| \[Impossible Fonts\]\[2\] \| \[2 changes\]\(#2-impossible-fonts\) \| \[`wallpapers/silk-dark.jpg`\]\[2f\] \| \[`{name(1)[:7]}`\]")

    def test_a_pin_is_proven_with_its_repository_its_commit_and_its_digests(self):
        self.run_("--write")
        pin = lambda w: w.pin["wallpapers"]  # noqa: E731
        dark, light = "wallpapers/silk-dark.jpg", "wallpapers/silk-light.jpg"
        for change, said in ((lambda w: pin(w).update(repository="rizonesoft/Other"), "names another repository"), (lambda w: pin(w).pop("repository"), "names another repository"), (lambda w: pin(w).update(commit=name(77)), "is no commit here"),
                             (lambda w: pin(w).update(commit=name(9999)), "is not on main"), (lambda w: pin(w).update(commit=name(1)[:7]), "names no whole commit"), (lambda w: w.pin.clear(), "names no whole commit"), (lambda w: setattr(w, "pin", ["wallpapers"]), "names no whole commit"),
                             (lambda w: pin(w).pop("files"), "names no files"), (lambda w: pin(w).update(files={}), "names no files"), (lambda w: pin(w)["files"].update({"web/silk-dark-1920.jpg": "0"}), "or one from elsewhere"),
                             (lambda w: pin(w)["files"].pop(light), f"it has {dark} and not {light}"), (lambda w: pin(w)["files"].update({dark: shell.digest(b"x")}), f"{dark} has another digest"), (lambda w: pin(w)["files"].update({dark: None}), f"{dark} has another digest"),
                             (lambda w: pin(w)["files"].update({"wallpapers/vesper-dark.jpg": "0"}), f"wallpapers/vesper-dark.jpg is not in {name(1)[:7]}"), (lambda w: w.theirs["ImpossibleFonts"].clear() or w.theirs["ImpossibleFonts"].update(other=b""), "inputs.json is not there")):
            with self.subTest(said=said):
                self.fault(change, "ImpossibleFonts: ", said)

    def test_no_answer_is_no_difference(self):
        self.run_("--write")
        self.page.write_text(before := "the page of yesterday\n")
        asked = sorted(set(self.world.asked))
        self.assertGreater(len(asked), 12)
        cut = lambda address: self.world.get(address)[:-9]  # noqa: E731
        for address in asked:
            for kind, answer in (("silence", drift.Unreachable("nobody")), ("html", b"<!doctype html><p>busy"), ("list", b"[]"), ("object", b"{}"), ("nothing", b""), ("cut", cut(address)), ("gone", None)):
                if kind == "gone" and address == f"{API}{US}/commits?sha={name(1)}&per_page=1":
                    continue     # the commit of a pin that is not here: a fault, and it has its test
                with self.subTest(address=address, kind=kind):
                    self.world.instead = {address: answer}
                    self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before))
        for address in (a for a in asked if "/git/trees/" in a):
            whole = self.world.answer(address)
            for broken in (whole | {"truncated": True}, whole | {"tree": whole["tree"] + [whole["tree"][-1] | {"sha": name(5)}]},
                           *(whole | {"tree": whole["tree"] + [{"path": "wallpapers/more.jpg", "sha": name(5)} | more]} for more in ({"type": "blob", "mode": "100000"}, {"type": "strange", "mode": "100644"}, {"type": "blob"}, {"mode": "100644"}, {"type": ["blob"], "mode": "100644"}))):     # cut off, one path twice, and a file of no known kind
                self.world.instead = {address: json.dumps(broken).encode()}
                self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before), address)
        self.world.instead = {}
        for owner in (None, 7):
            world = copy.deepcopy(self.world)
            world.rows[0]["owner"] = owner     # it may be a row of ours
            self.assertEqual((self.run_("--write", world=world)[0], self.page.read_text()), (os.EX_TEMPFAIL, before))
        self.world.rows = self.world.rows[4:]
        self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before))

    def test_every_page_of_an_answer_is_read_when_it_is_needed(self):
        first = self.world.commits
        self.world.commits = first + [first[-1] | {"wallpapers/vesper-dark.jpg": b"%d" % n} for n in range(250)]
        with mock.patch.object(drift, "get", self.world.get):
            found = [*importers.Here(US).history("wallpapers")]
        self.assertEqual((len(found), found[0][0], found[-1][0]), (253, name(254), name(1)))
        self.assertEqual(self.run_("--write"), (0, ""))     # Brand is behind the second page
        self.assertIn("[252 changes]" if self.world.commits[1] == first[2] else "[251 changes]", before := self.page.read_text())
        # A page that is missing, the first page again, and a commit that is not on main: no answer, and never the end of the list.
        one = json.dumps(self.world.answer(f"{API}{US}/commits?sha={name(254)}&path=wallpapers&per_page=100&page=1")).encode()
        strange = json.dumps([{"sha": name(9999), "commit": {"committer": {"date": "2026-12-01T10:00:00Z"}}}]).encode()
        dates = [json.dumps([{"sha": name(1), "commit": {"committer": {"date": date}}}]).encode() for date in ("2026-99-99T10:00:00Z", "2026-12-01T44:00:00Z", "2026-12-01", None)]
        for address, answer in (("wallpapers&per_page=100&page=2", None), ("wallpapers&per_page=100&page=2", one), ("silk-dark-1920.jpg&per_page=100&page=1", strange), *(("silk-dark-1920.jpg&per_page=100&page=1", date) for date in dates)):
            self.world.instead = {address: answer}
            with self.subTest(answer=str(answer)[:60]):
                self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before))
        # The strange commit stands before the right one, in the changes of a copy and in those of a pin.
        other = {"wallpapers/silk-dark.jpg": b"other", "wallpapers/silk-light.jpg": b"other"}
        self.world.branch[name(9999)] = PAIR | other
        for path in ("wallpapers", "wallpapers/silk-dark.jpg"):
            address = f"commits?sha={name(254)}&path={path}&per_page=100&page=1"
            self.world.instead = {address: json.dumps(json.loads(strange) + self.world.answer(API + US + "/" + address)[:99]).encode()}
            self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before), path)
        # A copy that is the newest needs one page, however long the list is.
        self.world.instead, self.world.asked = {}, []
        self.world.theirs["ImpossibleBrand"] = {k: v for k, v in self.world.commits[-1].items() if k.startswith("wallpapers/")}
        self.assertEqual(self.run_("--write"), (0, ""))
        self.assertEqual([a.rpartition("=")[2] for a in self.world.asked if "path=wallpapers&" in a], ["1"])

    def test_nothing_from_outside_reaches_the_page_as_it_came(self):
        """A bad value in every place of the list and of each answer: the page is not made, or it is made without a trace of it."""
        from common.shell import Site
        for folder in ("identity", "site", "tools/common"):
            shutil.copytree(ROOT / folder, self.root / folder, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        family = shell.facts() | {"guides": [g for g in shell.facts()["guides"] if g["file"] == "docs/who-uses-them.md"]}

        (self.root / "family.json").write_text(json.dumps(family))
        site = Site(self.root, name(1))

        def html():
            for page in [page for page in site.files if page.startswith("docs/")]:
                del site.files[page]
            site.guides()
            said = site.files["docs/who-uses-them/index.html"]
            return (said if isinstance(said, str) else said.decode()).partition('<article class="prose">')[2].partition("</article>")[0]

        def places(value, way=()):
            """Every place in an answer that holds a word or a number."""
            for key, one in value.items() if isinstance(value, dict) else enumerate(value):
                yield from places(one, (*way, key)) if isinstance(one, (dict, list)) else [(*way, key)]
        self.assertEqual(self.run_("--write")[0], 0)
        right = html()
        self.assertEqual([right.count(f'{word}="{mark}1-impossible-brand"') for word, mark in (("href", "#"), ("id", ""))], [1, 1])     # each number leads to its own changes
        self.assertEqual((right.count("<tr>"), right.count(f'href="https://github.com/{US}/commit/{name(1)}"'), right.count("<script"), "][" in right), (6, 4, 0, False))
        asked, made = sorted({a for a in self.world.asked if not a.endswith(".jpg")}), 0
        for bad in ("[EVIL](javascript:alert(1))", "<script>EVIL</script>", "a](https://EVIL.example/)", "a | EVIL\n\n# c"):
            for address in asked:
                whole = self.world.get(address)
                for way in places(json.loads(whole)):
                    answer = json.loads(whole)
                    inside = answer
                    for key in way[:-1]:
                        inside = inside[key]
                    inside[way[-1]] = bad
                    self.world.instead = {address: json.dumps(answer).encode()}
                    self.page.unlink(missing_ok=True)
                    code = self.run_("--write")[0]
                    self.assertEqual((code in (0, 1, os.EX_TEMPFAIL), self.page.exists()), (True, code == 0), (address, way))
                    if not code:
                        made += 1
                        self.assertNotIn("EVIL", self.page.read_text() + (shown := html()), (address, way))
                        self.assertEqual([link for link in re.findall(r'(?:href|src)="([^"]*)"', shown) if not re.match(r"https://(github\.com/rizonesoft/|[a-z]+\.impossibleos\.co/)|#\d-impossible-", link)], [], (address, way))
            self.world.instead = {}
            for key in ("name", "site", "repository"):
                other = json.loads(json.dumps(family))
                next(m for m in other["links"] if m["name"] == "Impossible Icons")[key] = bad
                (self.root / "family.json").write_text(json.dumps(other))
                self.page.unlink(missing_ok=True)
                self.assertEqual((self.run_("--write")[0], self.page.exists()), (1, False))
            (self.root / "family.json").write_text(json.dumps(family))
        self.assertGreater(made, 20)     # rows of others, and fields nobody reads
        self.assertEqual((self.run_("--write")[0], html()), (0, right))

    def test_the_page_is_replaced_whole_or_not_at_all(self):
        self.page.write_text(before := "the page of yesterday\n")
        refused, full = PermissionError(13, "refused"), OSError(28, "No space left on device")
        for what, broken in (("a refused rename", mock.patch.object(Path, "replace", side_effect=refused)), ("a full disk", mock.patch("os.fsync", side_effect=full))):
            with broken, self.subTest(what=what):
                code, said = self.run_("--write")
                self.assertEqual((code, self.page.read_text(), sorted(p.name for p in self.page.parent.iterdir())), (1, before, ["who-uses-them.md"]))
                self.assertIn("docs/who-uses-them.md could not be written: ", said)
        with mock.patch.object(World, "answer", autospec=True, side_effect=lambda world, address, real=World.answer: (self.page.write_text("somebody else"), real(world, address))[1]):
            self.assertEqual((self.run_("--write")[0], self.page.read_text()), (1, "somebody else"))

    def ended(self, command):
        """(exit code, output, errors). At the limit everything it started is ended with it."""
        run = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            out, err = run.communicate(timeout=300)
        finally:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(run.pid, signal.SIGKILL)
            run.wait()
        return run.returncode, out, err

    def repair(self, setup="", *words):
        """tools/drift.py with only this row, in a folder of its own, and the same small GitHub in each program it starts."""
        start = textwrap.dedent(f"""\
            import os, runpy, signal, sys
            from pathlib import Path
            here = os.getcwd()
            sys.path[:0] = [here + "/tools", {str(ROOT / "tests")!r}]
            from common import drift
            import test_importers as t
            w = t.World()
            {setup or "pass"}
            sys.modules.pop("importers"); sys.path.insert(0, here + "/tools")
            drift.get = w.get
            sys.argv = ["tools/importers.py", *sys.argv[1:]]
            runpy.run_path("tools/importers.py", run_name="__main__")
            """)
        family = json.loads((ROOT / "family.json").read_text())
        mine = next(r for r in family["rows"] if r["name"] == "importers")
        self.assertEqual((mine["check"], mine["make"], mine["here"]), (["python3", "tools/importers.py"], ["python3", "tools/importers.py", "--write"], ["docs/who-uses-them.md"]))
        family["rows"] = [mine | {key: [sys.executable, "-B", "-c", start, *mine[key][2:]] for key in ("check", "make")}]
        (self.root / "family.json").write_text(json.dumps(family))
        if not (self.root / ".git").exists():
            shutil.copytree(ROOT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
            subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        code, out, err = self.ended([sys.executable, "-B", "tools/drift.py", *words])
        return code, out + err.replace("importers: looking\n", "")

    def test_the_robot_makes_the_page_again_and_leaves_a_changed_copy_to_its_owner(self):
        self.page.write_text("the page of yesterday\n")
        code, said = self.repair()
        self.assertEqual((code, self.page.read_text()), (1, "the page of yesterday\n"), said)
        code, said = self.repair("", "--repair")
        self.assertEqual((code, "repaired: docs/who-uses-them.md" in said), (0, True), said)
        whole = self.page.read_text()
        self.assertIn("| [Impossible Brand][1] |", whole)
        self.assertEqual(self.repair(), (0, "importers: in step\n"))
        changed = 'w.theirs["ImpossibleIcons"]["site/light.jpg"] = b"retouched"'
        code, said = self.repair(changed, "--repair")
        self.assertEqual((code, "web/silk-light-1920.jpg was changed" in said, self.page.read_text()), (1, True, whole), said)
        self.assertEqual(self.repair("", "--repair"), (0, "importers: in step\n"))     # its owner put it right
        self.assertEqual(self.repair('w.instead = {"ImpossibleIcons/git": drift.Unreachable("nobody")}')[0], 0)     # nobody can say: no fault

    def test_a_run_that_is_killed_while_it_writes_leaves_the_old_page(self):
        self.page.write_text("the page of yesterday\n")
        self.repair()
        family = json.loads((self.root / "family.json").read_text())
        start = family["rows"][0]["make"][3].replace("sys.argv =", "Path.replace = lambda *_: os.kill(os.getpid(), signal.SIGKILL)\nsys.argv =")
        code, _, err = self.ended([sys.executable, "-B", "-c", start, "--write"])
        self.assertEqual((code, self.page.read_text()), (-signal.SIGKILL, "the page of yesterday\n"), err)


if __name__ == "__main__":
    unittest.main()
