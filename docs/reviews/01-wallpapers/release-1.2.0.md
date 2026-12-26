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

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T10:04:50Z
- Candidate: 02c9eb4a3501e7da31a6c75b3b785ad08564cfb9
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: 228bbc83772d615f

## adversarial: needs-attention

1. **P1.** GNOME can commit an incomplete recovery record. Path: A `gsettings get` process fails or is killed while the installer captures the original wallpaper. Evidence: ran the functions extracted from `install/gnome.sh:24-43,92` under `sh` with `get picture-uri` returning 1 and `keep` printing its argument. The output contained the header, options and dark URI, omitted the light URI and folder name, then printed `continued`. The command substitution loses the failure status. Installation can proceed without the information required to restore the wallpaper.

2. **P1.** The Windows Settings fallback can discard the original wallpaper snapshot without restoring it. Path: Install a design, remove its installed folder through Explorer, then uninstall through Settings. Evidence: traced `install/windows.ps1:170-173`. When both the script and its folder are absent, the fallback deletes the application and recovery keys without checking the active wallpaper or restoring its saved values. It also leaves the sign-in registration behind.

3. **P2.** GNOME records ownership before directory creation succeeds. Path: A generated directory name collides with an existing directory containing personal `light.jpg` or `dark.jpg` files. Evidence: traced `install/gnome.sh:88-95,44-48,65`. The installer records the name, `mkdir` refuses the collision, and subsequent removal deletes the existing pictures. The random suffix makes this uncommon, but the failed creation never revokes the ownership claim.

## integration: needs-attention

4. **P1.** Windows loses the retry route for a locked older installer. Path: Hold the installed Silk `windows.ps1` open without delete sharing, install Lumen, then uninstall through Settings while the lock remains. Evidence: traced `install/windows.ps1:188-191,109-115,170`. Reinstallation retains Silk's locked script in `Pieces`. Removal deletes Lumen's script before detecting the surviving Silk script. Once the lock is released, Settings runs the fallback, which checks only Lumen's directory and deletes the recovery key. Silk's script and directory remain permanently untracked.

5. **P2.** Windows Settings cannot finish interrupted removal when a personal file survives inside the active directory. Path: Add `holiday.jpg` to the installed directory, terminate removal immediately after it deletes `windows.ps1`, then retry through Settings without the ZIP. Evidence: traced `install/windows.ps1:109-115,170`. The fallback cannot delete the nonempty directory and treats its continued existence as an incomplete installation. It repeatedly demands the archive despite the documented archive-independent removal route in `docs/use.md:59`.

## source-defect: needs-attention

6. **P2.** The release reader accepts a complete omission of a design and its packs. Path: GitHub returns the aggregate ZIP and the complete Silk set for a release that should also contain Vesper, with matching checksums for the remaining assets. Evidence: traced `tools/release.py:284-298`. Both expected design membership and actual pack membership come from the same response. Removing Vesper's ordinary archive and all three packs leaves the sets equal. The reader cannot enforce the missing-file requirement in `todo/01-wallpapers/TODO-01-wallpapers.md:323`.

## consistency: needs-attention

7. **P3.** GNOME and Windows disagree about checksum manifest completeness. `install/gnome.sh:78-80` accepts additional valid checksum entries after the required pair, while `install/windows.ps1:121-124` requires exactly two entries. Append a third valid checksum line to an extracted pack and compare the installers.

## quality: needs-attention

8. **P2.** The browser check no longer establishes that a download occurs. Path: Run the keyboard and touch checks with a route that receives the expected URL but aborts the response. Evidence: traced `tools/browser/product.mjs:285-292`. `waitForRequest` resolves before delivery, and a failed response can leave the page URL unchanged. The check passes without receiving a file. The change weakens this assertion in every browser.

9. **P2.** The GNOME interruption suite omits the recovery record's internal operations. Path: Run the interruption suite with a failure during settings capture or between creation and replacement of the recovery link. Evidence: traced `tests/gnome.sh:109-123` and `install/gnome.sh:26-36`. The line selector begins at the removal branch, excluding the earlier helper bodies. It injects termination before `keep`, never inside it. Finding 1 therefore escapes the claimed interruption coverage.

10. **P2.** Windows interruption tests omit the combination of retained files and Settings recovery. Path: Run the suite with an older installed script held across replacement and removal. Evidence: traced `tests/windows.ps1:157-175,230-245`. Removal interruption cases begin with one fresh installation. The sharing-violation cases hold pictures exclusively. Neither exercises the script deletion order responsible for finding 4.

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

- Implemented: finding 1, the three settings are read once at the start, nothing goes on without all of them, and a record is kept only when it was put together whole, in d1038a2 at install/gnome.sh:54; tests/gnome.sh on GNOME 46 -> OK
- Implemented: finding 2, the line of Settings ends a removal only when it is written down that nothing but the program was left, and a folder that is gone for another reason keeps the record for the archive, in d1038a2 at install/windows.ps1:177; tests/windows.ps1 -> OK
- Implemented: finding 3, a name that is there already is not taken, and one whose folder could not be made is struck out again, in d1038a2 at install/windows.ps1:154; tests/windows.ps1 -> OK
- Implemented: finding 4, the line of Settings runs the program in whichever folder of ours still has one, so a held older one ends the removal later, in d1038a2 at install/windows.ps1:176; tests/windows.ps1 -> OK
- Implemented: finding 5, a file of the person in our folder no longer keeps that line from its end, in d1038a2 at tests/windows.ps1:261; tests/windows.ps1 -> OK
- Implemented: finding 7, a list with more than two lines is refused on GNOME too, in d1038a2 at install/gnome.sh:81; tests/gnome.sh on GNOME 46 -> OK
- Implemented: finding 8, Chromium and Firefox have to make the download again, and WebKit, which makes none of an answer that a test gives, has to have the whole answer of that very address, in d1038a2 at tools/browser/product.mjs:193; product.mjs in Chromium -> OK
- Implemented: finding 9, the kills begin at the first helper, inside the record and between its link and its name, and GNOME is silent at each question and each order once, in d1038a2 at tests/gnome.sh:126; tests/gnome.sh on GNOME 46 -> OK
- Implemented: finding 10, an old program that is held is tried across the next design, the refusal of Settings and its end, in d1038a2 at tests/windows.ps1:253; tests/windows.ps1 -> OK

## Writer note:

Finding 6 is not real where it is reported. `tools/release.py --publish` knows the designs of its commit and refuses, by name, a release that lacks a file of one of them, before anything is public (`same()`, tried in tests.test_release.Publish). The reader of the newest release has only the answer of GitHub: the list in `SHA256SUMS` is what was published, and the manifest beside it may already have a design that the release never had. To compare the two would refuse each release from the day a design is added.

## Round 3: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T10:36:28Z
- Candidate: 186f15497288897a453d966c74a00680c862f5ff
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 36
- Digest: 996822bec62eed93

## adversarial: needs-attention

1. **P1.** Windows forgets files that survive a failed installation. Path: A picture is successfully copied, another program opens it without delete sharing, and the next copy fails because the disk fills. Evidence: traced `install/windows.ps1:38-39,165-169`. Cleanup silently ignores the failed deletion and unconditionally restores the old `Pieces` list. Release the lock and run `-Remove`. The surviving picture and directory are permanently untracked.

2. **P2.** Both installers delete personal replacements for previously installed pictures. Path: Install Silk, replace its installed `light.jpg` with a personal photograph, then install Lumen or remove Silk. Evidence: traced `install/gnome.sh:47-50,67,123` and `install/windows.ps1:36-38,110-113,195`. Both infer file ownership from the recorded directory and filename alone. Neither distinguishes the replacement from the original picture.

## integration: needs-attention

3. **P2.** Windows Settings selects an unreadable older installer before a usable current one. Path: Hold Silk's installed `windows.ps1` with `FileShare.None`, install Lumen, then uninstall through Settings while the lock remains. Evidence: traced `install/windows.ps1:175-176,195-198`. The retained older folder precedes Lumen in `Pieces`. Settings invokes the first existing script without checking whether it can be read or trying the next script. Removal fails before restoring the wallpaper, despite a usable current installer.

## source-defect: needs-attention

4. **P2.** The release reader does not identify the missing pack by name. Path: GitHub returns a release missing Silk's GNOME archive, with matching checksums for the remaining assets. Evidence: traced `tools/release.py:296-303,309-313`. The membership mismatch raises a bare `ValueError`, which becomes a generic broken-answer diagnostic. `renew()` then returns success. This misses the named-file refusal required by `todo/01-wallpapers/TODO-01-wallpapers.md:323`.

## consistency: needs-attention

5. **P3.** GNOME still accepts an extra unterminated checksum record. Append `abc` without a newline after the two valid checksum lines. `install/gnome.sh:81-82` counts two newline characters and suppresses the checksum warning, whereas `install/windows.ps1:123-124` rejects three records. Ran `{ sha256sum /dev/null; sha256sum /dev/null; printf abc; } | sha256sum -c -` and observed two successful checks, a malformed-line warning and exit status 0.

## quality: needs-attention

6. **P2.** The GNOME interruption test counts termination attempts that never occur. Path: Run the existing interruption suite against the recovery-record helpers. Evidence: traced `tests/gnome.sh:111-124` and `install/gnome.sh:26-38,124`. The injected counter increments inside command substitutions, so it cannot accumulate across separate calls to `record`. The suite also accepts an uninterrupted successful install and removal without asserting that the intended termination happened. Ran a `sh` reproduction with three successive `text=$(record)` calls and the injected second-turn termination. All three returned `status=0 turn=0`.

7. **P2.** Windows interruption tests skip individual writes inside installation loops. Path: Run the existing interruption suite against the two-picture copy and uninstall-registration loops. Evidence: traced `tests/windows.ps1:136-156` and `install/windows.ps1:162,181-182`. The injector inserts termination before the entire loop line. It never terminates between picture copies or between individual registration values. The separate disk-full test at `tests/windows.ps1:214-227` throws a caught exception, which executes cleanup that an actual termination skips.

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

- Implemented: finding 1, a folder whose file is held when the disk is full stays on the list, and goes with the next way back, in bd2b5a6 at install/windows.ps1:168; tests/windows.ps1 -> OK
- Implemented: finding 3, the line of Settings begins with the newest program, so an older one that nobody can read does not stop it, in bd2b5a6 at install/windows.ps1:175; tests/windows.ps1 -> OK
- Implemented: finding 4, the reader names the first file that is missing, in bd2b5a6 at tools/release.py:304; tests.test_release.Newest -> OK
- Implemented: finding 5, half a line more in the list is refused on GNOME too, in bd2b5a6 at install/gnome.sh:81; tests/gnome.sh -> OK
- Implemented: finding 6, the turns are counted in a file, across the helpers, and a line that is never reached is a fault, in bd2b5a6 at tests/gnome.sh:118; tests/gnome.sh, 36 lines killed 50 times -> OK
- Implemented: finding 7, a run is killed between the turns of a loop too, between the two pictures and between the values of the entry, in bd2b5a6 at tests/windows.ps1:143; tests/windows.ps1 -> OK

## Writer note:

Finding 2 is not taken. A person who saves a picture over ours, by its very name, in the folder with a random name that the program made for itself, replaces our file and knows it. To tell the two apart by their bytes would leave behind each file that a killed run had written in half. `docs/use.md` says now what happens: a file beside them stays, and one that is saved over them goes with them.

This was the last look before 1.2.0. What the completion review of the section still finds goes into the next version.
