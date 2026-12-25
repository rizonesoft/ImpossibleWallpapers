#!/usr/bin/env python3
"""Which commit the website is published from: python3 tools/publish.py [commit], in a checkout of main with its history.

Only a commit whose tests passed is published, and each of them is, unless a newer one with passed tests has a run of its
own or is online already. So a run started again never brings an old site back, and a commit on top of a tested one that
has no tests of its own (a [skip ci] commit) or that failed them holds nothing back. pages.yml asks: a run after the tests
and drift.yml name the commit they tested; without a name it is the newest one on main whose tests passed.
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

from common.shell import ROOT, facts


def choose(commit, main, tested, online):
    """(the commit to publish or None, why). main: its commits, the newest first."""
    if not commit:
        commit = next((c for c in main if c in tested or c == online), None)     # online: drift.yml tests inside its own run
        return commit, "the newest commit whose tests passed" if commit else "no commit of main has passed its tests"
    if commit not in main:
        return None, f"{commit} is not on main"
    newer = next((c for c in main[:main.index(commit)] if c in tested or c == online), None)
    return (None, f"{commit} gives way to {newer}, which is newer and tested") if newer else (commit, "its tests passed")


def passed(runs):
    """The commits whose LAST tests passed: one that passed once and failed when it was tested again has not."""
    last = {run["commit"]: run["conclusion"] for run in sorted(runs, key=lambda run: run["updated"])}
    return {commit for commit, conclusion in last.items() if conclusion == "success"}


def published(home):
    """The commit that is online. A website without the file has none; no answer at all is a fault."""
    try:
        with urllib.request.urlopen(home + "/site.json", timeout=30) as answer:
            return json.load(answer)["commit"]
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def main():
    run = lambda *words: subprocess.run(words, cwd=ROOT, capture_output=True, text=True, check=True).stdout
    tested = passed(json.loads(run("gh", "api", f"repos/{facts()['repository']}/actions/workflows/tests.yml/runs?branch=main&status=completed&per_page=100",
                                   "--jq", '[.workflow_runs[] | select(.event == "push" or .event == "workflow_dispatch") | {commit: .head_sha, conclusion, updated: .updated_at}]')))
    commit, why = choose(sys.argv[1] if len(sys.argv) > 1 else "", run("git", "rev-list", "HEAD").split(), tested, published(facts()["about"]["homepage"]))
    print(f"::notice::{commit or 'nothing'} is published: {why}")
    if commit:
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"commit={commit}\n")


if __name__ == "__main__":
    main()
