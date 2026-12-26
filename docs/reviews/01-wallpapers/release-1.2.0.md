# Release 1.2.0

The repairs after the review round of the packs (D01-T01-s9.md), which is what goes out in 1.2.0: both installers, the names of the files, their tests on each system.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T06:26:36Z
- Candidate: 275ca6bb55aeee1b5e04376f4f4a9f9486ba9582
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: eb28730c59290c88

## adversarial: needs-attention

1. **P1.** GNOME deletes unrelated temporary files after installation. Path: Install Silk, create a personal `silk-light.jpg.new` beside the installed picture, then reinstall or remove Silk. Evidence: traced `install/gnome.sh:50,69,84`. Ownership of the final filename exempts its temporary sibling from collision checks. Reinstallation overwrites that sibling and removal deletes it.

2. **P1.** GNOME treats any empty recovery file as its own. Path: Create an empty `before` or `before.new` in the destination before installing or removing the pack. Evidence: traced `install/gnome.sh:23,38-51,71,81-82`. The ownership predicate accepts zero-length files without identifying their creator. Both operations can destroy unrelated files.

3. **P1.** Windows deletes unrelated pictures matching its filename convention. Path: Install Silk, add a personal `holiday-deadbeef-light.jpg` to its folder, then install Lumen or remove Silk. Evidence: traced `install/windows.ps1:33-36,102,125-126,168`. Once the registry key exists, matching filenames are sufficient authority to delete files, regardless of which installation created them.

## integration: needs-attention

4. **P1.** An interrupted Windows uninstall leaves Settings with a missing uninstaller. Path: Delete the extracted archive, uninstall through Settings, and terminate PowerShell immediately after the second deletion pass. Evidence: traced `install/windows.ps1:101-107,154`. The installed script disappears before the uninstall registration and recovery key. Settings still invokes the deleted script, preventing the promised retry.

5. **P1.** Windows can lose the original registry value type during interrupted restoration. Path: Start with an expandable wallpaper path, install a design, then terminate removal immediately after Windows displays the original picture. Evidence: traced `install/windows.ps1:37-40,89-96,107`. `Show-Picture` changes the current wallpaper before the original unexpanded value and type are restored. The next removal fails `Test-Own`, skips restoration and deletes the saved snapshot.

## source-defect: needs-attention

6. **P2.** The release reader silently ignores malformed pack extensions. Path: A GitHub release contains the ordinary archives and incorrectly named packs for every system, with matching published checksums. Evidence: traced `tools/packs.py:21` and `tools/release.py:279-298`. The general archive pattern accepts those filenames, the stricter pack pattern excludes them, and an empty `held` dictionary passes the completeness check. The response is treated as a release without packs, contrary to the named-file refusal requirement in `todo/01-wallpapers/TODO-01-wallpapers.md:323`.

## consistency: needs-attention

7. **P3.** GNOME reports a minimum version it never establishes. `install/gnome.sh:34` checks only whether `picture-uri-dark` exists. A system exposing that setting passes regardless of its version. The changed diagnostic therefore does not establish the stated GNOME 46 minimum.

## quality: needs-attention

8. **P1.** Windows interruption tests bypass the real restoration failure. Path: Run the removal interruption suite with an expandable original wallpaper value. Evidence: traced `tests/windows.ps1:155-166` and `install/windows.ps1:22,94-95`. The isolated registry branch disables the real `Show-Picture` call, and every removal interruption uses `$usual`, which contains a plain string. The suite cannot detect finding 5.

9. **P2.** Windows removal interruption tests preserve an unavailable recovery route. Path: Run the interruption suite after the installed uninstaller has deleted itself. Evidence: traced `tests/windows.ps1:160-166`. Every retry invokes the extracted `$silk` script. The separate locked-file test at `tests/windows.ps1:226-230` does not exercise termination after self-deletion, allowing finding 4 through.

10. **P2.** GNOME collision tests exercise only fresh installations. Path: Run the suite with a foreign temporary file created after a successful installation. Evidence: traced `tests/gnome.sh:137-148`. The collision loop creates nonempty files before installation, and the later ownership test uses an unrelated final filename. Neither exercises the ownership exemptions responsible for findings 1 and 2.

## optimization: approve

No measured performance target violation identified.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

- Implemented: finding 1, each run makes one new folder with a random name, which is written down before it is made, and only the three files it put there are ever deleted, so no name beside them can be taken for ours, in b3ff657 at install/gnome.sh:88; tests/gnome.sh on GNOME 46 and the newest -> OK
- Implemented: finding 2, the record is a link that holds its own text, so it is there whole or not at all, and an empty file is always of somebody else, in b3ff657 at install/gnome.sh:36; tests/gnome.sh on GNOME 46 and the newest -> OK
- Implemented: finding 3, ownership by a pattern of names is gone, and files that look like ours outlive three runs and the way back, also inside our own folder, in b3ff657 at install/windows.ps1:35; tests/windows.ps1, 497 checks -> OK
- Implemented: finding 4, the line that Settings runs does what was left when the program is gone already, and throws nothing away while a picture of ours is there, in b3ff657 at install/windows.ps1:170; tests/windows.ps1, 497 checks -> OK
- Implemented: finding 5, going back is written down before it begins, so a run that is killed after the picture is shown goes on and gives the kind of the value back, in b3ff657 at install/windows.ps1:100; tests/windows.ps1, 497 checks -> OK
- Implemented: finding 6, a release from 1.2.0 on has a file of each system for each design, and a name that is neither a pack nor an archive of a design is refused, in b3ff657 at tools/release.py:33; tests.test_release.Newest -> OK
- Implemented: finding 7, the script says what it looked for and on what it is tried, and claims no minimum that it did not look up, in b3ff657 at install/gnome.sh:51; tests/gnome.sh on GNOME 46 and the newest -> OK
- Implemented: finding 8, the test writes the picture as Windows does, as plain text, and tries each line with a value of folder names too, in b3ff657 at tests/windows.ps1:68; tests/windows.ps1, 497 checks -> OK
- Implemented: finding 9, each kill on the way back is followed by the very line that Settings runs, by the archive, or by another design, in b3ff657 at tests/windows.ps1:163; tests/windows.ps1, 497 checks -> OK
- Implemented: finding 10, files of somebody else are put there before, between and after runs, filled and empty, in b3ff657 at tests/gnome.sh:137; tests/gnome.sh on GNOME 46 and the newest -> OK
