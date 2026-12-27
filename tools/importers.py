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
from datetime import datetime
from functools import cache
from urllib.parse import quote

from common import drift
from common.shell import ROOT, digest, facts, save

PAGE = "docs/who-uses-them.md"
HOME, API = "https://github.com/", "https://api.github.com/repos/"
MUST = {"copy": {"kind", "owner", "from", "consumer", "to"}, "pin": {"kind", "owner", "from", "consumer", "to", "key"}}
MAY = {"copy": {"review", "part", "but"}, "pin": {"review", "proof"}}     # as tools/family_sync.py of Impossible SDK says it
PATH, SHA, NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*"), re.compile("[0-9a-f]{40}"), re.compile("[A-Za-z0-9]+(?:[ .-][A-Za-z0-9]+)*")

# The page has one maker, so what a person has to say on it stands here.
TOP = """# Who uses the wallpapers

These projects have files from here. Each file was compared, byte for byte, with the commits of [this repository]({home}), so the commit below is the one the project really has.

"""
NEWS = "What is new since then?"
END = """
## What does it mean to be behind?

It counts the changes of just these files since the commit the project has. A project takes a new version when it is ready, so being behind is no fault. A copy that somebody changed is one, and its owner is asked to put it right.

## Is this still true?

A robot compares every copy again each six hours, and [its last looks]({home}/actions/workflows/drift.yml) are public. A look that got no answer leaves this page as it was.

## Is Impossible OS missing?

The wallpapers are drawn for it, but its copy of Silk is older than this list and is not compared yet.

## May I use them too?

Yes. [The licence](../LICENSE) asks you to name the source.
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
        sha, day = SHA.fullmatch(entry["sha"])[0], datetime.strptime(entry["commit"]["committer"]["date"], "%Y-%m-%dT%H:%M:%SZ").date().isoformat()
    except (KeyError, TypeError, ValueError):
        raise drift.Unreachable(f"{API}{address}: a commit without its name or its date") from None
    return sha, day


class Here:
    """The public main of this repository, as it stood at one moment."""
    def __init__(self, repository):
        self.repository = repository
        self.head, self.files = drift.tree(repository)
        self.at, self.page, self.stands = cache(self.at), cache(self.page), cache(self.stands)

    def at(self, commit):
        """{path: blob} of everything in a commit. A link or a module says so before its blob, so it equals no file. A list that is cut off is no answer."""
        said = drift.told(f"{API}{self.repository}/git/trees/{commit}?recursive=1") or {}
        listed = said.get("tree")
        if said.get("truncated") is not False or not isinstance(listed, list) or not listed \
                or not all(isinstance(e, dict) and isinstance(e.get("path"), str) and isinstance(e.get("sha"), str) and SHA.fullmatch(e["sha"])
                           and isinstance(e.get("type"), str) and e.get("mode") in drift.MODES.get(e["type"], ()) for e in listed) \
                or len({e["path"] for e in listed}) != len(listed):
            raise drift.Unreachable(f"{self.repository}: the files of {commit[:7]} could not be listed")
        return {e["path"]: e["sha"] if e["mode"] in ("100644", "100755") else f"no file {e['sha']}" for e in listed if e["type"] != "tree"}

    def page(self, path, number):
        address = f"{self.repository}/commits?sha={self.head}&path={quote(path)}&per_page=100&page={number}"
        said = items(address)
        if said is None or not said and number == 1:
            raise drift.Unreachable(f"{API}{address}: no commit is named")
        return [dated(entry, address) for entry in said]

    def history(self, path):
        """(commit, day) of each commit on main that changed this file or folder, the newest first. A page is asked for when it is needed, and each commit is proven to be on main before it counts."""
        seen, number, more = set(), 1, True
        while more:
            found = self.page(path, number)
            for commit, day in found:
                if commit in seen:
                    raise drift.Unreachable(f"{self.repository}: {commit[:7]} is named twice among the changes of {path}")
                if not self.stands(commit):
                    raise drift.Unreachable(f"{self.repository}: {commit[:7]} is named among the changes of main and is not on it")
                seen.add(commit)
                yield commit, day
            number, more = number + 1, len(found) == 100

    def stands(self, commit):
        """Is this commit on main?"""
        way = (drift.told(f"{API}{self.repository}/compare/{commit}...{self.head}?per_page=1&page=2") or {}).get("status")
        if way not in ("ahead", "identical", "behind", "diverged"):
            raise drift.Unreachable(f"{self.repository}: nobody says whether {commit[:7]} is on main")
        return way in ("ahead", "identical")

    def last(self, commit, path=""):
        """(commit, day) of the newest commit up to this one, the one that changed the path when there is one. None: there is no such commit."""
        address = f"{self.repository}/commits?sha={commit}{f'&path={quote(path)}' if path else ''}&per_page=1"
        said = items(address)
        if said is not None and len(said) != 1:
            raise drift.Unreachable(f"{API}{address}: this is not one commit")
        return said and dated(said[0], address)


def file(repository, commit, name, listed):
    """The bytes of a file at a commit, when they are the ones its list of files names."""
    data = drift.get(f"https://raw.githubusercontent.com/{repository}/{commit}/{quote(name)}")
    if data is None or drift.blob(data) != listed:
        raise drift.Unreachable(f"{repository}: {name} of {commit[:7]} does not come as it is listed")
    return data


def part(files, path):
    """What a file or a folder holds: {"": blob} for a file, {the way inside: blob} for a folder."""
    return {name[len(path) + 1:]: blob for name, blob in files.items() if name == path or name.startswith(path + "/")}


def match(here, path, theirs, some=False):
    """(commit, day, the changes of these files since then) of the newest commit whose files these are, or some of its files."""
    nearest, since, after = None, [], None
    for commit, day in here.history(path):
        ours = {name: blob for name, blob in part(here.at(commit), path).items() if name in theirs or not some}
        if after and after[1] != ours:     # with some of the files, a commit may have changed only the others
            since.append(after[0])
        after = (commit, day), ours
        if ours == theirs:
            return commit, day, since
        differ = sorted(name for name in ours.keys() | theirs.keys() if ours.get(name) != theirs.get(name))
        if nearest is None or len(differ) < len(nearest[2]):
            nearest = commit, ours, differ
    commit, ours, differ = nearest
    said = [f"{name or path} {'is missing' if name not in theirs else 'is not from here' if name not in ours else 'was changed'}" for name in differ[:3]]
    raise Fault(", ".join(said) + (f" and {len(differ) - 3} more" if len(differ) > 3 else "") + f"; {commit[:7]} is the nearest commit")


def late(here, path, commit):
    """The changes of this file on main after a commit. A file that was changed back has both, so its bytes do not say it."""
    then, since = here.last(commit, path), []
    for one in here.history(path):
        if then and one[0] == then[0]:
            return since
        since.append(one)
    raise drift.Unreachable(f"{here.repository}: the changes of {path} up to {commit[:7]} are not among those of main")


def right(row, members):
    """None, or what is wrong with the form of a row."""
    kind = row.get("kind")
    if not isinstance(kind, str) or kind not in MUST:
        return f"its kind is {str(kind)[:40]!r}, and copy and pin are known here"
    if strange := sorted(MUST[kind] ^ row.keys() - MAY[kind], key=str):
        return f"{str(strange[0])[:40]!r} is {'missing' if strange[0] in MUST[kind] else 'not known here'}"
    if wrong := [key for key in ("from", "to") if not isinstance(row[key], str) or not PATH.fullmatch(row[key])]:
        return f"{wrong[0]} is no path inside a repository"
    if kind == "pin" and not (isinstance(row["key"], list) and row["key"] and all(isinstance(k, str) and k for k in row["key"])):
        return "key is no list of names"
    if wrong := [key for key in ("review", "part") if row.get(key, True) is not True]:
        return f"{wrong[0]} is true or it is not there"
    if "proof" in row and not (isinstance(row["proof"], str) and re.fullmatch(r"[a-z0-9-]+\.yml", row["proof"])):
        return "proof is no workflow"
    if "but" in row and not (row.get("part") and isinstance(row["but"], list) and row["but"] and all(isinstance(path, str) and PATH.fullmatch(path) for path in row["but"])):
        return "but names no files of a folder with part"
    return None if isinstance(row["consumer"], str) and row["consumer"] in members else "it is not in the family of family.json"


def standing(row, theirs):
    """{the way inside: blob} of what the importer has in the place of a row, and nothing in it is a link."""
    found = part({path: (path, *held) for path, held in theirs[1].items()}, row["to"])
    if not found:
        raise Fault(f"{row['to']} is not there")
    if linked := sorted(path for path, _, runs in found.values() if runs is None):
        raise Fault(f"{linked[0]} is a link and no file")
    return {name: blob for name, (_, blob, _) in found.items()}


def copied(here, row, theirs):
    """The lines of the page for a copy, and each file of ours it holds."""
    files = {name: blob for name, blob in standing(row, theirs).items() if name not in row.get("but", ())}
    if not files:
        raise Fault(f"{row['to']} holds nothing from here")
    return [(row["from"], row["to"], *match(here, row["from"], files, "part" in row))], [f"{row['from']}/{name}".rstrip("/") for name in files]


def pinned(here, row, theirs):
    """The lines of the page for a pin, one for each file it took, and these files."""
    listed = standing(row, theirs)
    if [*listed] != [""]:
        raise Fault(f"{row['to']} is a folder")
    try:
        held = drift.strict(file(row["repository"], theirs[0], row["to"], listed[""]))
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
    if not (one := here.last(commit)):
        raise Fault(f"{commit[:7]} is no commit here")
    if one[0] != commit:
        raise drift.Unreachable(f"{here.repository}: another commit came for {commit[:7]}")
    if not here.stands(commit):
        raise Fault(f"{commit[:7]} is not on main")
    ours, lines = here.at(commit), []
    for name, sum_ in sorted(files.items()):
        if not SHA.fullmatch(ours.get(name, "")):
            raise Fault(f"{name} is not in {commit[:7]}")
        if digest(file(here.repository, commit, name, ours[name])) != sum_:
            raise Fault(f"{name} has another digest than in {commit[:7]}")
        lines.append((name, row["to"], commit, one[1], late(here, name, commit)))
    return lines, [*files]


def look(root=ROOT):
    """(the faults, the lines of the page): each row of the list has its own."""
    f = facts(root)
    owner, name = f["repository"].split("/")
    members = {m["repository"].removeprefix(f"{HOME}{owner}/"): m for m in f["links"]
               if m["repository"] and m["repository"].startswith(f"{HOME}{owner}/") and NAME.fullmatch(m["name"]) and all(drift.ADDRESS.fullmatch(m[key] or HOME) for key in ("site", "repository"))}
    rows = (drift.told(f"https://raw.githubusercontent.com/{drift.SDK}/main/site/family.json") or {}).get("rows")
    if not isinstance(rows, list) or not all(isinstance(row, dict) and isinstance(row.get("owner"), str) for row in rows):
        raise drift.Unreachable("Impossible SDK shows no list, or one with a row that names no owner")
    rows = [row for row in rows if row.get("owner") == name and row.get("consumer") != name]
    if not rows:
        raise drift.Unreachable("the list of Impossible SDK names nobody who uses the wallpapers")
    here, tree, faults, lines, places, wrong, has = Here(f["repository"]), cache(drift.tree), [], [], set(), set(), set()
    for row in rows:
        who = row.get("consumer") if isinstance(row.get("consumer"), str) and PATH.fullmatch(row["consumer"]) else "a row"
        try:
            if why := right(row, members):
                raise Fault("a row of the list of Impossible SDK is not right: " + why)
            place = who.lower(), row["to"].lower(), tuple(row.get("key", ()))
            if place in places:
                raise Fault(f"two rows of the list of Impossible SDK are about {row['to']}")
            places.add(place)
            if not part(here.files, row["from"]):
                raise Fault(f"{row['from']} is not here, and the list of Impossible SDK names it")
            row = row | {"repository": f"{owner}/{who}"}
            found, files = (pinned if row["kind"] == "pin" else copied)(here, row, tree(row["repository"]))
            lines += [(members[who], row["repository"], *line) for line in found]
            has |= {(who, name) for name in files}
        except Fault as error:
            faults.append(f"{who}: {error}")
            wrong.add(who)
    # A design is a pair, so nobody has one light of it alone.
    for who, source in sorted(has):
        other = re.sub("-(light|dark)(?=[.-])", lambda m: "-dark" if m[1] == "light" else "-light", source)
        if who not in wrong and other != source and (who, other) not in has:
            faults.append(f"{who}: it has {source} and not {other}")
    return faults, lines


def page(lines, repository):
    """The page: Markdown whose rows are short, because each address stands below."""
    rows, links, news = [], [], []
    for n, (member, theirs, source, to, commit, day, since) in enumerate(sorted(lines, key=lambda line: (line[0]["name"], line[2])), 1):
        state = f"[{len(since)} change{'s' * (len(since) > 1)}](#{n}-{member['name'].lower().replace('.', '').replace(' ', '-')})" if since else "newest"
        rows.append(f"| [{member['name']}][{n}] | {state} | [`{source}`][{n}f] | [`{commit[:7]}`][{n}c] | {day} |")     # on a phone only the first ones are seen at once
        links += [f"[{n}]: {member['site'] or member['repository']}", f"[{n}f]: {HOME}{theirs}/{'blob' if '.' in to.rpartition('/')[2] else 'tree'}/main/{to}", f"[{n}c]: {HOME}{repository}/commit/{commit}"]
        news += [f"### {n}. {member['name']}\n\n`{source}` changed in " + ", ".join(f"[`{one[:7]}`]({HOME}{repository}/commit/{one}) of {when}" for one, when in since) + "."] if since else []
    table = "\n".join(["| Who | Behind | What | Commit | From |", "| --- | --- | --- | --- | --- |", *rows, "", *links]) + "\n"
    return TOP.format(home=HOME + repository) + table + (f"\n## {NEWS}\n\n" + "\n\n".join(news) + "\n" if news else "") + END.format(home=HOME + repository)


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
    try:
        if save(place, text, sure=lambda: stands() == old):
            return 0
        print(f"{PAGE} was changed while GitHub was asked: run this again")
    except OSError as error:
        print(f"{PAGE} could not be written: {error}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
