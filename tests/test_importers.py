"""tools/importers.py with a small GitHub of its own: what each repository holds is said here, and every question is answered from it."""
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
        self.branch = {name(99): PAIR}     # not on main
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
        found = re.fullmatch(rf"{API}{US}/commits\?sha={newest}&path=([^&]+)&per_page=100&page=(\d+)", address)
        changed = [n for n in range(len(self.commits), 0, -1) if importers.part(self.commits[n - 1], found[1]) != (importers.part(self.commits[n - 2], found[1]) if n > 1 else {})]
        return [entry(name(n)) for n in changed][100 * int(found[2]) - 100:100 * int(found[2])]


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
        self.assertEqual([(who[0], what[0], links[what[1]], commit[0], links[commit[1]], date, late.split("]")[0]) for who, what, commit, date, late in seen], [
            ("Impossible Brand", "wallpapers", "https://github.com/rizonesoft/ImpossibleBrand/tree/main/wallpapers", name(2)[:7], f"{home}/commit/{name(2)}", day(2), "[1 change"),
            ("Impossible Fonts", "wallpapers/silk-dark.jpg", "https://github.com/rizonesoft/ImpossibleFonts/blob/main/inputs.json", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Fonts", "wallpapers/silk-light.jpg", "https://github.com/rizonesoft/ImpossibleFonts/blob/main/inputs.json", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Icons", "web/silk-dark-1920.jpg", "https://github.com/rizonesoft/ImpossibleIcons/blob/main/site/dark.jpg", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest"),
            ("Impossible Icons", "web/silk-light-1920.jpg", "https://github.com/rizonesoft/ImpossibleIcons/blob/main/site/light.jpg", name(1)[:7], f"{home}/commit/{name(1)}", day(1), "newest")])
        self.assertEqual({links[who[1]] for who, *_ in seen}, {f"https://{word}.impossibleos.co/" for word in ("brand", "fonts", "icons")})
        self.assertEqual(links["1b"], f"{home}/commits/main/wallpapers")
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

    def test_a_copy_that_is_no_commit_here_is_named_with_its_file(self):
        self.run_("--write")
        icons, brand = (lambda w: w.theirs["ImpossibleIcons"]), (lambda w: w.theirs["ImpossibleBrand"])
        self.fault(lambda w: icons(w).update({"site/light.jpg": b"retouched"}), "ImpossibleIcons: web/silk-light-1920.jpg was changed", name(1)[:7])
        self.fault(lambda w: icons(w).pop("site/light.jpg"), "ImpossibleIcons: site/light.jpg is not there")
        self.fault(lambda w: brand(w).update({"wallpapers/silk-dark.jpg": b"retouched"}), "ImpossibleBrand: silk-dark.jpg was changed", name(2)[:7])
        self.fault(lambda w: brand(w).pop("wallpapers/vesper-dark.jpg"), "ImpossibleBrand: vesper-dark.jpg is missing")
        self.fault(lambda w: brand(w).update({"wallpapers/own.jpg": b"own"}), "ImpossibleBrand: own.jpg is not from here")
        self.fault(lambda w: w.links.update({"site/light.jpg": True}), "ImpossibleIcons: site/light.jpg is a link")
        self.fault(lambda w: w.links.update({"wallpapers/silk-dark.jpg": True}), "ImpossibleBrand: wallpapers is a link or has one in it")
        out = self.fault(lambda w: (icons(w).update({"site/light.jpg": b"1"}), brand(w).update({"wallpapers/own.jpg": b"own"})), "ImpossibleIcons", "ImpossibleBrand")
        self.assertEqual(out.count("\n"), 2)     # each has its own line, and one light alone is not said again

    def test_a_row_of_the_list_that_is_not_right_is_named(self):
        self.run_("--write")
        icons = self.world.rows[1]
        for change, said in ((lambda r: r.update({"from": "web/gone.jpg"}), "web/gone.jpg is not here"), (lambda r: r.update(kind="made"), "'made'"), (lambda r: r.update(kind=["copy"]), "its kind is"),
                             (lambda r: r.update(part=True), "'part' is not known here"), (lambda r: r.pop("to"), "'to' is missing"), (lambda r: r.update(to="../x"), "to is no path"), (lambda r: r.update(to="/x"), "to is no path"),
                             (lambda r: r.update({"from": 7}), "from is no path"), (lambda r: r.update(consumer="Strangers"), "Strangers: "), (lambda r: r.update(consumer="](x)"), "a row: "), (lambda r: r.update(consumer=None), "a row: ")):
            with self.subTest(said=said):
                self.fault(lambda w: change(w.rows[1]), said)
        self.fault(lambda w: w.rows[3].update(key="commit"), "ImpossibleFonts", "key is no list of names")
        self.fault(lambda w: w.rows.append(dict(icons)), "ImpossibleIcons: two rows", "site/dark.jpg")
        self.fault(lambda w: w.rows.append(icons | {"from": "web/silk-light-1920.jpg"}), "ImpossibleIcons: two rows", "site/dark.jpg")
        self.fault(lambda w: w.rows.pop(2), "ImpossibleIcons: it has web/silk-dark-1920.jpg and not web/silk-light-1920.jpg")

    def test_a_pin_is_proven_with_its_repository_its_commit_and_its_digests(self):
        self.run_("--write")
        pin = lambda w: w.pin["wallpapers"]  # noqa: E731
        dark, light = "wallpapers/silk-dark.jpg", "wallpapers/silk-light.jpg"
        for change, said in ((lambda w: pin(w).update(repository="rizonesoft/Other"), "names another repository"), (lambda w: pin(w).pop("repository"), "names another repository"), (lambda w: pin(w).update(commit=name(77)), "is no commit here"),
                             (lambda w: pin(w).update(commit=name(99)), "is not on main"), (lambda w: pin(w).update(commit=name(1)[:7]), "names no whole commit"), (lambda w: w.pin.clear(), "names no whole commit"), (lambda w: setattr(w, "pin", ["wallpapers"]), "names no whole commit"),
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
                if kind == "gone" and ("commits?sha=" in address and "path=" not in address):
                    continue     # the commit of a pin that is not here: a fault, and it has its test
                with self.subTest(address=address, kind=kind):
                    self.world.instead = {address: answer}
                    self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before))
        for address in (a for a in asked if "/git/trees/" in a):
            self.world.instead = {address: json.dumps(json.loads(self.world.answer(address) and json.dumps(self.world.answer(address))) | {"truncated": True}).encode()}
            self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before), address)
        self.world.instead = {}
        self.world.rows = self.world.rows[4:]
        self.assertEqual((self.run_("--write")[0], self.page.read_text()), (os.EX_TEMPFAIL, before))

    def test_every_page_of_an_answer_is_read(self):
        first = self.world.commits
        self.world.commits = first + [first[-1] | {"wallpapers/vesper-dark.jpg": b"%d" % n} for n in range(250)]
        with mock.patch.object(drift, "get", self.world.get):
            found = importers.Here(US).history("wallpapers")
        self.assertEqual((len(found), found[0][0], found[-1][0]), (253, name(254), name(1)))

    def test_nothing_from_outside_reaches_the_page_as_it_came(self):
        from common.shell import Site
        for bad in ("[x](javascript:alert(1))", "<script>alert(1)</script>", "a](https://evil.example/)", "a | b\n\n# c"):
            for change in (lambda w: w.rows[1].update({"from": bad}), lambda w: w.rows[1].update(to=bad), lambda w: w.rows[1].update(consumer=bad), lambda w: w.pin["wallpapers"].update(commit=bad), lambda w: w.pin["wallpapers"]["files"].update({bad: bad}),
                           lambda w: w.pin["wallpapers"]["files"].update({"wallpapers/" + bad: bad}), lambda w: w.theirs["ImpossibleBrand"].update({"wallpapers/" + bad: b""})):
                world = copy.deepcopy(self.world)
                change(world)
                self.assertIn(self.run_("--write", world=world)[0], (1, os.EX_TEMPFAIL))
                self.assertFalse(self.page.exists())
            family = json.loads((ROOT / "family.json").read_text())
            next(m for m in family["links"] if m["name"] == "Impossible Icons")["name"] = bad
            (self.root / "family.json").write_text(json.dumps(family))
            self.fault(lambda w: None, "ImpossibleIcons: ", "it is not in the family")
            shutil.copy(ROOT / "family.json", self.root)
            dates = copy.deepcopy(self.world)
            dates.instead = {"&per_page=100&page=1": json.dumps([{"sha": name(1), "commit": {"committer": {"date": bad}}}]).encode()}
            self.assertEqual(self.run_("--write", world=dates)[0], os.EX_TEMPFAIL)
        self.assertEqual(self.run_("--write")[0], 0)
        family["guides"], family["links"] = [g for g in family["guides"] if g["file"] == "docs/who-uses-them.md"], shell.facts()["links"]
        (self.root / "family.json").write_text(json.dumps(family))
        for folder in ("identity", "site", "tools/common"):
            shutil.copytree(ROOT / folder, self.root / folder, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        site = Site(self.root, name(1))
        site.guides()
        html = site.files["docs/who-uses-them/index.html"]
        body = (html if isinstance(html, str) else html.decode()).partition('<article class="prose">')[2].partition("</article>")[0]
        self.assertEqual((body.count("<tr>"), body.count(f'href="https://github.com/{US}/commit/{name(1)}"'), body.count("<script"), "][" in body), (6, 4, 0, False))

    def test_the_page_is_replaced_whole_or_not_at_all(self):
        self.page.write_text(before := "the page of yesterday\n")
        for call, error in (("replace", PermissionError(13, "refused")), ("write_bytes", OSError(28, "No space left on device"))):
            self.addCleanup(mock.patch.stopall)
            with mock.patch.object(Path, call, side_effect=error) if call == "replace" else mock.patch("os.fsync", side_effect=error), self.subTest(call=call):
                try:
                    code = self.run_("--write")[0]
                except OSError:
                    code = 1
                self.assertEqual((code, self.page.read_text(), sorted(p.name for p in self.page.parent.iterdir())), (1, before, ["who-uses-them.md"]))
        with mock.patch.object(World, "answer", autospec=True, side_effect=lambda world, address, real=World.answer: (self.page.write_text("somebody else"), real(world, address))[1]):
            self.assertEqual((self.run_("--write")[0], self.page.read_text()), (1, "somebody else"))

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
        done = subprocess.run([sys.executable, "-B", "tools/drift.py", *words], cwd=self.root, capture_output=True, text=True, timeout=120)
        return done.returncode, done.stdout + done.stderr.replace("importers: looking\n", "")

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
        done = subprocess.run([sys.executable, "-B", "-c", start, "--write"], cwd=self.root, capture_output=True, text=True, timeout=60)
        self.assertEqual((done.returncode, self.page.read_text()), (-signal.SIGKILL, "the page of yesterday\n"), done.stderr)


if __name__ == "__main__":
    unittest.main()
