import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import publish
from common import repairs
import windows_host
from common.shell import facts

MAIN = ["e", "d", "c", "b", "a"]     # the newest first


class Which(unittest.TestCase):
    def test_a_commit_without_tests_of_its_own_holds_nothing_back(self):
        self.assertEqual(publish.choose("d", MAIN, {"d", "b"}, "b")[0], "d")

    def test_an_older_commit_gives_way(self):
        self.assertIsNone(publish.choose("b", MAIN, {"d", "b"}, "a")[0])
        self.assertIsNone(publish.choose("b", MAIN, {"b"}, "c")[0])

    def test_the_commit_that_is_online_may_be_published_again(self):
        self.assertEqual(publish.choose("d", MAIN, {"d"}, "d")[0], "d")

    def test_what_is_not_on_main_is_never_published(self):
        self.assertIsNone(publish.choose("x", MAIN, {"x"}, "a")[0])

    def test_by_hand_the_newest_tested_commit_is_taken(self):
        self.assertEqual(publish.choose("", MAIN, {"c", "a"}, "a")[0], "c")
        self.assertIsNone(publish.choose("", MAIN, set(), None)[0])

    def test_by_hand_what_drift_published_stays(self):
        self.assertEqual(publish.choose("", MAIN, {"d"}, "e")[0], "e")

    def test_the_last_tests_of_a_commit_count(self):
        ran = lambda commit, conclusion, hour: {"commit": commit, "conclusion": conclusion, "updated": f"2026-12-25T0{hour}:00:00Z"}
        self.assertEqual(publish.passed([ran("a", "failure", 3), ran("a", "success", 1), ran("b", "success", 2), ran("b", "cancelled", 1), ran("c", "failure", 1)]), {"b"})
        self.assertEqual(publish.passed([]), set())

    def test_the_site_says_that_it_was_read_back(self):
        """The issue of drift.yml closes only on this word."""
        text = (ROOT / ".github/workflows/pages.yml").read_text()
        for words in ("value: ${{ jobs.proven.outputs.proven }}", "proven: ${{ steps.back.outputs.proven }}", 'echo proven=yes >> "$GITHUB_OUTPUT"'):
            self.assertEqual(text.count(words), 1, words)
        self.assertLess(text.index("--live-only"), text.index("echo proven=yes"))

    def test_the_workflow_asks_this_program(self):
        text = (ROOT / ".github/workflows/pages.yml").read_text()
        self.assertIn("COMMIT: ${{ inputs.commit || github.event.workflow_run.head_sha }}", text)
        self.assertIn('run: python3 tools/publish.py "$COMMIT"', text)
        self.assertIn("github.event.workflow_run.conclusion == 'success'", text)


class Repairs(unittest.TestCase):
    def test_a_real_patch(self):
        with tempfile.TemporaryDirectory() as place:
            git = lambda *words: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *words], cwd=place, capture_output=True, text=True, check=True).stdout
            git("init", "-q")
            (Path(place) / "tools/common").mkdir(parents=True)
            (Path(place) / ".github").mkdir()
            for name in ("family.json", "tools/common/a.py", "tools/common/gone.py", ".github/x.yml", "AGENTS.md"):
                (Path(place) / name).write_text("1")
            git("add", "-A")
            git("commit", "-qm", "x")
            look = lambda: repairs.refused(git("diff", "--cached", "--raw", "-z", "--no-renames"), facts()["rows"])
            for name in ("family.json", "tools/common/a.py", "tools/common/new.py"):
                (Path(place) / name).write_text("2")
            (Path(place) / "tools/common/gone.py").unlink()
            git("add", "-A")
            self.assertEqual(look(), [])
            (Path(place) / ".github/x.yml").write_text("2")
            (Path(place) / "AGENTS.md").unlink()
            (Path(place) / "tools/common/link").symlink_to("/etc/passwd")
            git("add", "-A")
            self.assertEqual(look(), [".github/x.yml belongs to no row that is repaired", "AGENTS.md belongs to no row that is repaired", "tools/common/link is no plain file (120000)"])

    def test_nonsense_is_refused(self):
        self.assertEqual(repairs.refused("x", facts()["rows"]), ["the repair cannot be read"])

    def test_the_job_that_writes_asks_before_it_commits(self):
        text = (ROOT / ".github/workflows/drift.yml").read_text()
        self.assertIn("python3 tools/common/repairs.py", text)
        self.assertLess(text.index("python3 tools/common/repairs.py"), text.index("git commit"))


class Windows(unittest.TestCase):
    def test_powershell_is_found_without_the_path_of_windows_and_its_answer_is_read_as_bytes(self):
        for said, met in ((b"True\r\n", True), (b"False\r\n", False), (b"\x81\x8d", False)):
            with mock.patch.object(windows_host.shutil, "which", return_value=None), mock.patch.object(windows_host.subprocess, "run", return_value=mock.Mock(returncode=0, stdout=said)) as run:
                self.assertIs(windows_host.met("desktop"), met)
                self.assertEqual(run.call_args.args[0][0], windows_host.WSL)
                self.assertNotIn("text", run.call_args.kwargs)

    def test_only_the_desktop_of_this_session_counts(self):
        self.assertIn("SessionId -eq $mine", windows_host.CHECKS["desktop"])


if __name__ == "__main__":
    unittest.main()
