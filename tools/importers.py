#!/usr/bin/env python3
"""Who uses the wallpapers: each copy in another repository is compared with the public commits of main here.

    python3 tools/importers.py             a line for each fault; exit 1 with one, exit 75 when GitHub does not answer
    python3 tools/importers.py --write     the same, and docs/who-uses-them.md is made when no copy has a fault

Impossible SDK keeps the list (site/family.json). A row of the kind copy names a file or a folder; it equals one commit
here, or somebody changed it. A row of the kind pin names a JSON file that holds a commit, and beside it the digests of
the files it took. Being behind is no fault: each owner decides when to take the newest. A copy that equals nothing is one.
GitHub is asked for the commits, not git, because tools/drift.py makes a file in a copy of this folder without .git.
"""
import argparse
import os
import re
import sys
from functools import cache
from urllib.parse import quote

from common import drift
from common.shell import ROOT, digest, facts, save

PAGE = "docs/who-uses-them.md"
HOME, API = "https://github.com/", "https://api.github.com/repos/"
KEYS = {"copy": ({"kind", "owner", "from", "consumer", "to"}, {"review"}), "pin": ({"kind", "owner", "from", "consumer", "to", "key"}, {"review", "proof"})}
PATH, SHA, DATE, NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*"), re.compile("[0-9a-f]{40}"), re.compile(r"(\d{4}-\d\d-\d\d)T\d\d:\d\d:\d\dZ"), re.compile("[A-Za-z0-9]+(?:[ .-][A-Za-z0-9]+)*")

# The page has one maker, so what a person has to say on it stands here.
TOP = """# Who uses the wallpapers

These projects have files from here. Each file was compared, byte for byte, with the commits of [this repository]({home}), so the commit below is the one the project really has.

"""
END = """
**Behind** counts the changes of just these files since that commit, and leads to them. A project takes a new version when it is ready, so being behind is no fault.

Impossible OS, for which the wallpapers are drawn, has a copy of Silk that is older than this list, so it is not compared yet.

Do you use them too? [The licence](../LICENSE) says what is asked of you: name the source.
"""


class Fault(Exception):
    """An answer that is whole and says something wrong."""


def items(address):
    """A list that GitHub answers with, or None when what is asked about is not there."""
    data = drift.get(API + address)
    if data is None:
        return None
    try:
        said = drift.strict(data)
    except (ValueError, RecursionError):
        said = None
    if not isinstance(said, list):
        raise drift.Unreachable(f"{API}{address}: what came is no list")
    return said


def dated(entry, address):
    """(commit, day) of one entry in a list of commits."""
    try:
        sha, day = SHA.fullmatch(entry["sha"])[0], DATE.fullmatch(entry["commit"]["committer"]["date"])[1]
    except (KeyError, TypeError):
        raise drift.Unreachable(f"{API}{address}: a commit without its name or its date") from None
    return sha, day


class Here:
    """The public main of this repository, as it stood at one moment."""
    def __init__(self, repository):
        self.repository = repository
        self.head, self.files = drift.tree(repository)
        self.at = cache(self.at)
        self.history = cache(self.history)

    def at(self, commit):
        """{path: blob} of every file in a commit. A list that is cut off is no answer."""
        said = drift.told(f"{API}{self.repository}/git/trees/{commit}?recursive=1") or {}
        listed = said.get("tree")
        if said.get("truncated") is not False or not isinstance(listed, list) or not listed \
                or not all(isinstance(e, dict) and isinstance(e.get("path"), str) and isinstance(e.get("sha"), str) and SHA.fullmatch(e["sha"]) and isinstance(e.get("mode"), str) for e in listed):
            raise drift.Unreachable(f"{self.repository}: the files of {commit[:7]} could not be listed")
        return {e["path"]: e["sha"] for e in listed if e["mode"] in ("100644", "100755")}

    def history(self, path):
        """[(commit, day)] of each commit on main that changed this file or folder, the newest first."""
        found, page, more = [], 1, True
        while more:
            address = f"{self.repository}/commits?sha={self.head}&path={quote(path)}&per_page=100&page={page}"
            said = items(address)
            found += [dated(entry, address) for entry in said or []]
            page, more = page + 1, len(said or []) == 100
        if not found:
            raise drift.Unreachable(f"{self.repository}: no commit is named that changed {path}")
        return found

    def commit(self, name):
        """The day of a commit that main holds."""
        address = f"{self.repository}/commits?sha={name}&per_page=1"
        said = items(address)
        if said is None:
            raise Fault(f"{name[:7]} is no commit here")
        way = (drift.told(f"{API}{self.repository}/compare/{name}...{self.head}?per_page=1&page=2") or {}).get("status")
        if way in ("behind", "diverged"):
            raise Fault(f"{name[:7]} is not on main")
        sha, day = dated(said[0], address) if said else (None, None)
        if way not in ("ahead", "identical") or sha != name:
            raise drift.Unreachable(f"{self.repository}: nobody says whether {name[:7]} is on main")
        return day


def file(repository, commit, name, listed):
    """The bytes of a file at a commit, when they are the ones its list of files names."""
    data = drift.get(f"https://raw.githubusercontent.com/{repository}/{commit}/{quote(name)}")
    if data is None or drift.blob(data) != listed:
        raise drift.Unreachable(f"{repository}: {name} of {commit[:7]} does not come as it is listed")
    return data


def part(files, path):
    """What a file or a folder holds: {"": blob} for a file, {the way inside: blob} for a folder."""
    return {name[len(path) + 1:]: blob for name, blob in files.items() if name == path or name.startswith(path + "/")}


def match(here, path, theirs):
    """(commit, day, how many changes it is behind) of the newest commit whose files these are."""
    nearest = None
    for behind, (commit, day) in enumerate(here.history(path)):
        ours = part(here.at(commit), path)
        if ours == theirs:
            return commit, day, behind
        differ = sorted(name for name in ours.keys() | theirs.keys() if ours.get(name) != theirs.get(name))
        if nearest is None or len(differ) < len(nearest[2]):
            nearest = commit, ours, differ
    commit, ours, differ = nearest
    said = [f"{name or path} {'is missing' if name not in theirs else 'is not from here' if name not in ours else 'was changed'}" for name in differ[:3]]
    raise Fault(", ".join(said) + (f" and {len(differ) - 3} more" if len(differ) > 3 else "") + f"; {commit[:7]} is the nearest commit")


def right(row, members):
    """None, or what is wrong with the form of a row."""
    kind = row.get("kind")
    if not isinstance(kind, str) or kind not in KEYS:
        return f"its kind is {str(kind)[:40]!r}, and copy and pin are known here"
    must, may = KEYS[kind]
    if strange := sorted(must ^ row.keys() - may, key=str):
        return f"{str(strange[0])[:40]!r} is {'missing' if strange[0] in must else 'not known here'}"
    if wrong := [key for key in ("from", "to") if not isinstance(row[key], str) or not PATH.fullmatch(row[key])]:
        return f"{wrong[0]} is no path inside a repository"
    if kind == "pin" and not (isinstance(row["key"], list) and row["key"] and all(isinstance(k, str) for k in row["key"])):
        return "key is no list of names"
    return None if isinstance(row["consumer"], str) and row["consumer"] in members else "it is not in the family of family.json"


def copied(here, row, theirs):
    """The lines of the page for a copy."""
    if any(path == row["to"] or path.startswith(row["to"] + "/") for path, (_, runs) in theirs[1].items() if runs is None):
        raise Fault(f"{row['to']} is a link or has one in it")
    files = part({path: blob for path, (blob, _) in theirs[1].items()}, row["to"])
    if not files:
        raise Fault(f"{row['to']} is not there")
    return [(row["from"], row["to"], *match(here, row["from"], files))]


def pinned(here, row, theirs):
    """The lines of the page for a pin: one for each file it took."""
    if row["to"] not in theirs[1]:
        raise Fault(f"{row['to']} is not there")
    try:
        held = drift.strict(file(row["repository"], theirs[0], row["to"], theirs[1][row["to"]][0]))
    except (ValueError, RecursionError):
        raise Fault(f"{row['to']} is no JSON") from None
    *way, last = row["key"]
    for key in way:
        held = held.get(key) if isinstance(held, dict) else None
    if not isinstance(held, dict) or not isinstance(held.get(last), str) or not SHA.fullmatch(held[last]):
        raise Fault(f"{row['to']} names no whole commit")
    if held.get("repository") != here.repository:
        raise Fault(f"{row['to']} names another repository than {here.repository}")
    commit, files = held[last], held.get("files")
    if not isinstance(files, dict) or not files or not all(PATH.fullmatch(name) and name.startswith(row["from"] + "/") for name in files):
        raise Fault(f"{row['to']} names no files of {row['from']}, or one from elsewhere")
    day, ours, lines = here.commit(commit), here.at(commit), []
    for name, sum_ in sorted(files.items()):
        if name not in ours:
            raise Fault(f"{name} is not in {commit[:7]}")
        if digest(file(here.repository, commit, name, ours[name])) != sum_:
            raise Fault(f"{name} has another digest than in {commit[:7]}")
        lines.append((name, row["to"], commit, day, match(here, name, {"": ours[name]})[2]))
    return lines


def look(root=ROOT):
    """(the faults, the lines of the page): each row of the list has its own."""
    f = facts(root)
    owner, name = f["repository"].split("/")
    members = {m["repository"].removeprefix(f"{HOME}{owner}/"): m for m in f["links"]
               if m["repository"] and m["repository"].startswith(f"{HOME}{owner}/") and NAME.fullmatch(m["name"]) and all(drift.ADDRESS.fullmatch(m[key] or HOME) for key in ("site", "repository"))}
    rows = (drift.told(f"https://raw.githubusercontent.com/{drift.SDK}/main/site/family.json") or {}).get("rows")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise drift.Unreachable("Impossible SDK shows no list")
    rows = [row for row in rows if row.get("owner") == name and row.get("consumer") != name]
    if not rows:
        raise drift.Unreachable("the list of Impossible SDK names nobody who uses the wallpapers")
    here, tree, faults, lines, places, wrong = Here(f["repository"]), cache(drift.tree), [], [], set(), set()
    for row in rows:
        who = row.get("consumer") if isinstance(row.get("consumer"), str) and PATH.fullmatch(row["consumer"]) else "a row"
        try:
            if why := right(row, members):
                raise Fault("a row of the list of Impossible SDK is not right: " + why)
            place = who, row["to"], tuple(row.get("key", ()))
            if place in places:
                raise Fault(f"two rows of the list of Impossible SDK are about {row['to']}")
            places.add(place)
            if not part(here.files, row["from"]):
                raise Fault(f"{row['from']} is not here, and the list of Impossible SDK names it")
            row = row | {"repository": f"{owner}/{who}"}
            lines += [(members[who], row["repository"], *line) for line in (pinned if row["kind"] == "pin" else copied)(here, row, tree(row["repository"]))]
        except Fault as error:
            faults.append(f"{who}: {error}")
            wrong.add(who)
    # A design is a pair, so nobody has one light of it alone.
    has = {(theirs.partition("/")[2], source) for _, theirs, source, *_ in lines}
    for who, source in sorted(has):
        other = re.sub("-(light|dark)(?=[.-])", lambda m: "-dark" if m[1] == "light" else "-light", source)
        if who not in wrong and other != source and (who, other) not in has:
            faults.append(f"{who}: it has {source} and not {other}")
    return faults, lines


def page(lines, repository):
    """The page: Markdown whose rows are short, because each address stands below."""
    rows, links = [], []
    for n, (member, theirs, source, to, commit, day, behind) in enumerate(sorted(lines, key=lambda line: (line[0]["name"], line[2])), 1):
        late = f"[{behind} change{'s' * (behind > 1)}][{n}b]" if behind else "newest"
        rows.append(f"| [{member['name']}][{n}] | {late} | [`{source}`][{n}f] | [`{commit[:7]}`][{n}c] | {day} |")     # on a phone only the first ones are seen at once
        links += [f"[{n}]: {member['site'] or member['repository']}", f"[{n}f]: {HOME}{theirs}/{'blob' if '.' in to.rpartition('/')[2] else 'tree'}/main/{to}", f"[{n}c]: {HOME}{repository}/commit/{commit}"]
        links += [f"[{n}b]: {HOME}{repository}/commits/main/{source}"] if behind else []
    return TOP.format(home=HOME + repository) + "\n".join(["| Who | Behind | What | Commit | From |", "| --- | --- | --- | --- | --- |", *rows, "", *links]) + "\n" + END


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    asked, place = parser.parse_args(), ROOT / PAGE
    stands = lambda: place.read_text(encoding="utf-8") if place.exists() else None
    old = stands()     # before GitHub is asked, which takes a while
    try:
        faults, lines = look()
    except drift.Unreachable as error:
        print(f"nobody can say now who uses the wallpapers: {error}")
        return os.EX_TEMPFAIL     # tools/drift.py: unreachable, and nothing changes
    if faults:
        print("\n".join(faults))
        return 1
    text = page(lines, facts()["repository"])
    if text == old:
        return 0
    if not asked.write:
        print(f"{PAGE} is not what the projects have now: python3 tools/importers.py --write")
        return 1
    if not save(place, text, sure=lambda: stands() == old):
        print(f"{PAGE} was changed while GitHub was asked: run this again")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
