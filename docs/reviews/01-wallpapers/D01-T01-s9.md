# D01 T01 §9: Pictures that follow the day

One file for each system that sets both lights of a design at once, and then follows the appearance of that system.

## Plan self-check:

1. Tried on the systems before the plan was fixed, on 2026-12-26, with Lumen: Windows Server 2025 (the build of Windows 11 24H2) and macOS 15 and newest on GitHub's machines (run 51879935868 and the one after it, on a branch that is gone again), and GNOME 46 in a container here.
2. Windows: both theme packs opened and set picture and colour. The program changed the picture within four seconds each time the app colour changed, and `-Remove` brought the wallpaper from before back and left no program and no folder. It waits for a notice of the registry and asks nothing in between; it holds about 100 MB, because PowerShell does.
3. macOS: the newest one shows the dark picture in the dark appearance after one choice. macOS 15 keeps the light one when a program sets the file, and does the same with a picture of Apple, so there the person has to choose "Automatic" beside the picture. `docs/use.md` says it, and says that it was not tried by hand.
4. GNOME: the Settings show Lumen by its name with both halves, and the desktop changes with the style. A background file needs the whole path of its pictures, so a script has to write it on the computer; a ready file cannot work.
5. A slide show and Spotlight are not one file that could be put back. The Windows program refuses them with a reason, and takes them only with `-Force`.
6. HEIC is made with `pillow-heif`, a new row in `requirements.txt` that only the maker needs. Encoding takes long (up to three minutes for one design here under load), so tests use small pictures, and the whole set is made for a release alone.
7. The test on this computer uses a branch of the registry that is its own and calls nothing that shows a wallpaper. Only GitHub's machines get a real one.
8. The section ends with version 1.2.0, because its proofs are about published files. A public release is never taken back; a fault in it is answered with 1.2.1.
9. The first plan review asked for a wider threat model, and it was given in 472d3ae, so the plan is reviewed again as it stands now. Its 14 answers are in the first chain.
10. Built and tried since: `tests/windows.ps1` finds no fault in 144 checks here and on GitHub, and `systems.yml` is green on Windows, macOS 15 and newest, GNOME 46 and newest (run 51889751182), and red on each of the five when a pack has its two lights changed over (run 51889813325).
11. To reverse it: take `tools/packs.py`, `install/`, `systems.yml` and the row on the website away. Published releases stay.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T03:35:50Z
- Candidate: b42bccaf0f0fdb027af32c106ef6127a7f656241
- Effort: medium
- Lenses: plan
- Lines: 34
- Digest: 5f440e6a30217c0c

1. **P1.** GNOME removal can replace a wallpaper chosen later. §9 lines 318 and 328. Path: A user changes only the dark background after installation, then removes the pack. Evidence: traced `install/gnome.sh:20,27-32`, which checks ownership of the light URI alone before restoring both URIs and the fit setting. `tests/gnome.sh:82-84` changes both together. Require independent ownership checks, preservation of later choices and removal tests for each setting changed separately.

2. **P1.** Installation and removal can destroy existing files. §9 lines 318, 328 and 330. Path: A user already has files in the destination directory, or adds a picture there after installation. Evidence: traced `install/gnome.sh:34-35,53-55` and `install/windows.ps1:81-85,113-115`. GNOME recursively deletes the directory and matching XML files. Windows replaces and deletes fixed filenames without establishing their ownership. Require collision handling, an inventory of owned files and tests proving unrelated files survive installation, replacement and removal.

3. **P1.** The Windows refusal has a documented destructive bypass. §9 lines 318 and 330. Path: A user with Spotlight, a slideshow or different wallpapers per monitor follows the installer’s suggested `-Force` option. Evidence: traced `docs/use.md:68` and `install/windows.ps1:12,96-105`. The override permits replacing configurations the installer cannot restore. Remove the override and its instructions, or implement and prove complete restoration for those configurations.

4. **P1.** Disk-full, locked-file and interrupted replacement recovery lack enforceable acceptance criteria. §9 lines 318, 328, 330 and 335. Path: A second design installation runs out of space or encounters a locked destination after replacing the first picture. Evidence: traced `install/windows.ps1:113-119` and `install/gnome.sh:48-75`. Pictures are committed individually. `tests/gnome.sh:86-99` injects exits before selected lines, which cannot reproduce failed writes or replacement operations. Require preservation of the previous usable pair and restoration record, actionable failure messages, and fault injection during installation, design replacement and removal. Verify both retry and removal after each failure.

5. **P1.** A partially extracted picture can be installed as valid. §9 lines 318, 322, 328 and 330. Path: Extraction stops after creating a truncated JPEG with the expected filename. Evidence: traced `install/gnome.sh:41-45` and `install/windows.ps1:89-95`. Both installers check filenames and presence without establishing picture integrity. Require validation against the intended originals before changing persisted state, with tests for empty, truncated, mismatched and missing pictures.

6. **P1.** The Windows watcher can remain active after the user chooses another wallpaper. §9 line 330. Path: A user chooses a different background without changing the app colour. Evidence: traced `install/windows.ps1:53-61`. The watcher checks wallpaper ownership only when starting or receiving a colour notification. Require immediate detection of wallpaper replacement, termination and removal of automatic startup. Test the real watcher without triggering a subsequent colour change.

7. **P1.** macOS 15 can pass without ever displaying the dark picture. §9 lines 318, 324, 329 and 335. Path: A supported macOS 15 user follows the published installation instructions. Evidence: traced `.github/workflows/systems.yml:68-75`, `tests/mac.sh:45-52` and `docs/use.md:78-82`. The appearance round trip runs only on macOS 26 or newer, and the documented Automatic menu remains untried on 15. Require executable or attended proof on macOS 15 that the documented selection changes both ways and restores the previous wallpaper.

8. **P1.** The Windows release gate does not establish supported desktop or sign-in behaviour. §9 lines 318, 324, 330 and 335. Path: A standard Windows 11 24H2 user signs out and back in after installation. Evidence: traced `.github/workflows/systems.yml:41-60` and `tests/windows_desktop.ps1:56-61`. The job uses `windows-2025` and manually executes the registry command instead of exercising sign-in. Require evidence on Windows 11 with a non-administrator account, native PowerShell 5.1, actual sign-in, missed colour changes, single-instance startup and removal across sign-in.

9. **P1.** The systems checkpoint can pass a broken design. §9 lines 322-324, 331 and 335. Path: A release contains a swapped pair in a design other than Lumen or Silk. Evidence: traced `tests/gnome.sh:35,44-48`, `tests/mac.sh:43-52` and `tests/windows_desktop.ps1:44-53,71-77`. Desktop proof samples two designs, Windows theme proof samples one, and GNOME compares the screen against pictures extracted from the pack under test. Require independent comparisons against the committed originals for every published pair and theme, with a deliberate swap in an otherwise untested design proving the gate fails.

10. **P1.** External GitHub responses can direct destructive release operations without sufficient validation. §9 lines 318, 323, 326 and 332. Path: A malformed or hostile release-list response supplies a different release ID while claiming the requested tag, draft status and bot author. Evidence: traced `tools/release.py:135-142,174-175,209-222`. The publisher deletes the returned draft by ID without independently confirming its identity. Require strict response validation and fresh confirmation of the exact draft before mutation, with refusal tests proving inconsistent responses cause no deletion or publication.

11. **P2.** The published verification instructions do not enforce the required signing workflow. §9 line 332. Path: A user follows the documented command to verify a downloaded pack. Evidence: traced `docs/use.md:94-102`. The command restricts the repository alone, while the acceptance criterion requires `release.yml` as well. Require the workflow-bound command in the documentation and test it against a valid file, altered file, unsigned earlier release and an attestation from another workflow.

12. **P2.** The website acceptance check misses required interaction and fallback behaviour. §9 lines 315-317, 325 and 331. Path: A visitor uses touch, disables JavaScript or follows the installation help link before downloading. Evidence: traced `design/SPEC.md:15-18`, `tools/website.py:66-69` and the keyboard-only browser criterion at `todo/01-wallpapers/TODO-01-wallpapers.md:331`. Require actual touch and keyboard activation, accessible names including the help link, working instructions, correct download targets without JavaScript and proof that an incomplete release cannot expose a broken row.

13. **P2.** Windows theme installation lacks tested reversal. §9 lines 325 and 330. Path: A user opens either standalone `.themepack` and wants their previous wallpaper and colours back. Evidence: traced `docs/use.md:72` and `tests/windows_desktop.ps1:71-78`. The instructions require saving the previous theme manually, while the test stops after checking the new theme. Require the save, apply and restore journey to be exercised, including read-back of the previous picture and colour settings.

14. **P3.** The release step assumes a version change already made. §9 line 326. `family.json:4` and `CHANGELOG.md:5` already declare 1.2.0, while `release.json:2` records 1.1.0. Replace the version bump instruction with verification of the existing version and notes, followed by publication and read-back of the public release and regenerated website.

15. **P3.** The installation experience falls short of the strongest Windows alternative. §9 lines 315, 325 and 330-331. [Auto Dark Mode](https://github.com/AutoDarkMode/Windows-Auto-Night-Mode) is the benchmark. Within this surface, offer a directly launchable, non-administrator install and removal experience, clear confirmation of the active design and automatic switching, and an accessible recovery route that remains available after Downloads is cleared. Test those journeys from the downloaded archive.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1, each setting of GNOME is asked by itself whether it is still ours, only those are given back, and each one changed later is tried by itself and before a second design, in 6fe9a0f
- Planned: gap 2, a file is written only where nothing stands or where our own record names it, and only those files are deleted, on GNOME by the list in the file before and on Windows by names that hold the checksum, in 6fe9a0f
- Planned: gap 3, -Force and its instructions are gone, and Spotlight of a new Windows 11 is refused too, in 6fe9a0f
- Planned: gap 4, a design never writes over another, all files are whole before the setting changes, and a full disk of seven sizes, a held file and a file that cannot be written are tried with both a retry and a removal, in 6fe9a0f
- Planned: gap 5, each archive has the checksums of its two pictures, and a missing, empty, half or wrong picture and a broken list are refused before anything changes, in 6fe9a0f
- Planned: gap 6, the program is told when the wallpaper changes too, ends at once and takes its start away, which is tried on the real desktop while the colour stays, in 6fe9a0f
- Planned: gap 7, the menu of macOS 15 is operated in the Settings of a real macOS 15, the desktop then follows both ways for each design, and docs/use.md says these steps, in 6fe9a0f
- Planned: gap 8, the check runs on Windows 11 itself and on the server of the same build, as an account without administrator rights, and Explorer starts the program from the list of the sign-in, in 6fe9a0f
- Planned: gap 9, each design and each theme pack is compared with the originals in the repository on every desktop, and one changed design that no earlier check used turns them red, in 6fe9a0f
- Planned: gap 10, a draft is asked for once more by its own number and deleted only when number, tag, state and author agree, with tests for each, in 6fe9a0f
- Planned: gap 11, docs/use.md names the workflow in the command, and a file of another workflow is refused in the proof after publishing, in 6fe9a0f
- Planned: gap 12, the browser check loads each file by keyboard and by touch without JavaScript, follows the help to its steps, and a release that lacks a file of a design gives no row, in 6fe9a0f
- Planned: gap 13, a saved theme is opened after the theme packs and its picture and both colours are read back, in 6fe9a0f
- Planned: gap 14, step 5 of the build order checks the version and its notes instead of raising it, in 6fe9a0f
- Planned: gap 15, Use.cmd and Remove.cmd work with a double click, Settings, Apps lists it and takes it away without the archive, and each window says what is there now, in 6fe9a0f

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T05:23:16Z
- Candidate: 81ab791ece5485f33dd9c44421f343752dec5bbd
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 44
- Digest: 4fc9cc8d026b1695

## adversarial: needs-attention

1. **P1.** Windows loses its recovery state during a replacement installation. `install/windows.ps1:136-137` deletes the existing registry backup before renaming its replacement. Path: Install Silk, choose a personal wallpaper, install Lumen and terminate the installer between those operations. Evidence: traced through `install/windows.ps1:86,121-124,132-137`. Removal reports nothing installed, while another installation refuses the existing files because the ownership key is missing. Neither documented recovery action works.

2. **P1.** GNOME overwrites existing temporary files without establishing ownership. `install/gnome.sh:64-75,78-80` checks only the final picture and XML names. Path: An existing `before.new`, `silk-light.jpg.new` or corresponding XML temporary file occupies the destination when Silk is installed. Evidence: traced through the unchecked redirections and copies at lines 75 and 78-80. Existing contents are destroyed. Line 37 also deletes `before.new` on removal without establishing ownership.

3. **P1.** GNOME treats an unrelated wallpaper as its own. `install/gnome.sh:23-30` identifies ownership by directory prefix. Path: Put `holiday.jpg` in the installation directory, select it as the background after installation, then remove the pack. Evidence: traced through lines 26 and 41-45. Removal replaces the personal wallpaper with the earlier background even though `holiday.jpg` was never installed by the script.

4. **P1.** Windows can destroy its own uninstall entry point during a failed removal. `install/windows.ps1:99-103` deletes the installed script before establishing whether every picture can be removed. Path: Discard the extracted ZIP, hold an installed JPEG open without delete sharing, then uninstall through Settings. Evidence: traced through lines 36, 99-103 and 146. The picture remains, the Apps entry remains, and its uninstall command points to a deleted script. Releasing the lock and retrying through Settings fails.

## integration: needs-attention

5. **P1.** Release discovery accepts the wrong file format for a platform. `tools/packs.py:21` permits either extension for every kind. Path: GitHub returns a checksum-consistent release containing `impossible-wallpapers-silk-mac-1.2.0.zip` alongside the Windows and GNOME ZIPs. Evidence: ran `python3 -c` against the candidate's `NAME` expression with that filename and obtained `{'design': 'silk', 'kind': 'mac'}`. `tools/release.py:279-295` accepts the three kinds and `tools/website.py:66-68` advertises the ZIP as the Mac download.

6. **P1.** Windows accepts a wallpaper that cannot be restored. `install/windows.ps1:124-137` records the previous picture's path without checking that the picture is available. Path: Windows still displays a cached personal wallpaper whose original JPEG has been moved or deleted. Install a design and remove it. Evidence: traced through lines 127-135 and 89-95. The installer replaces the displayed wallpaper without retaining a recoverable picture, then removal passes the missing path to `Show-Picture`.

## source-defect: needs-attention

7. **P2.** The Windows recovery instructions promise more than the installer provides. `docs/use.md:60-66` promises removal without the ZIP and successful recovery after interruption. Path: Follow those instructions after either the interrupted replacement in finding 1 or the held-file removal in finding 4. Evidence: traced through `install/windows.ps1:86,99-103,121-122,136-137`. Both documented recovery routes have reachable failure states.

## consistency: needs-attention

8. **P3.** The GNOME installer and its documentation disagree on the supported minimum. `install/gnome.sh:32` identifies GNOME 42 as the minimum, while `docs/use.md:83` and the section's accepted model specify GNOME 46. Reproduce by reading the installer’s refusal message alongside the documented requirement.

## quality: needs-attention

9. **P1.** The Windows interruption test misses the broken recovery path. `tests/windows.ps1:132-147` initializes a fresh registry for every installation interruption and checks complete cleanup only after another installation. Path: Interrupt a replacement installation after the user has selected another wallpaper, as in finding 1. Evidence: traced through `tests/windows.ps1:48-53,136-147`. The fixture removes the existing ownership state before each trial, and the first `-Remove` is checked only against desktop values. The surviving files and missing ownership key escape detection.

10. **P2.** The Windows desktop test does not exercise both automatic transitions for every design. `tests/windows_desktop.ps1:72-78` installs each design in light mode and switches it to dark. Only the last design is switched back and checked. Path: A design other than Lumen fails its automatic dark-to-light transition. Evidence: traced through lines 72-78. The next iteration installs another design before checking the previous one's light picture, so that regression can pass.

11. **P2.** The browser test exercises keyboard and touch downloads for only the first design. `tools/browser/product.mjs:281-294` selects one card through `document.querySelector('.packs')` and substitutes a one-byte response for every GitHub download. Path: A later design has a download that fails when activated. Evidence: traced through lines 265-275 and 285-294. Later cards receive focus and attribute checks only. The required per-design activation test never reaches them.

12. **P2.** The held-file removal test conceals the broken Settings retry. `tests/windows.ps1:221-226` retries through the extracted archive's script. Path: A user removes the extracted ZIP before uninstalling through Settings, as explicitly supported by `docs/use.md:60`. Evidence: traced through `tests/windows.ps1:221-226` and `install/windows.ps1:99-103,146`. The test retains an independent executable copy that the documented user need not have.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

- Implemented: finding 1, the settings from before are written as a whole under a number of their own, and one value then turns from the older ones to them, so that a kill between any two lines keeps one that is whole, in 4af2dd5 at install/windows.ps1:144; tests/windows.ps1 on a Windows of its own registry branch -> OK
- Implemented: finding 2, before.new and each picture or list that ends in .new are refused when somebody else made them, and removal deletes only a file that begins with our own first line, in 4af2dd5 at install/gnome.sh:22; tests/gnome.sh in GNOME 46 -> OK
- Implemented: finding 3, a background is ours only when our own list names its file, so a picture of the person in our folder stays, in 4af2dd5 at install/gnome.sh:28; tests/gnome.sh in GNOME 46 -> OK
- Implemented: finding 4, the script that Settings, Apps runs goes last, after every picture is gone, in 4af2dd5 at install/windows.ps1:101; tests/windows.ps1 on a Windows of its own registry branch -> OK
- Implemented: finding 5, each system has its own ending in the name of a file, and a ZIP for the Mac is no download, in 4af2dd5 at tools/packs.py:21; tests.test_packs -> OK
- Implemented: finding 6, a background whose file is gone is refused with its path before anything changes, and one that goes later is named when the design is taken away, in 4af2dd5 at install/windows.ps1:137; tests/windows.ps1 on a Windows of its own registry branch -> OK
- Implemented: finding 7, both ways back that the instructions promise work after a kill and after a held file, without the ZIP, in 4af2dd5 at tests/windows.ps1:229; tests/windows.ps1 on a Windows of its own registry branch -> OK
- Implemented: finding 8, the script asks for GNOME 46 like the instructions, in 4af2dd5 at install/gnome.sh:34; tests/gnome.sh in GNOME 46 -> OK
- Implemented: finding 9, each kill is tried on a fresh system and over another design with a wallpaper chosen in between, and each time the settings, the files and the entries are compared after going back, in 4af2dd5 at tests/windows.ps1:141; tests/windows.ps1 on a Windows of its own registry branch -> OK
- Implemented: finding 10, each design is switched to dark and back to light on the desktop before the next one comes, in 4af2dd5 at tests/windows_desktop.ps1:77; Systems on GitHub -> OK
- Implemented: finding 11, each file of each design is loaded by keyboard and by touch, in 4af2dd5 at tools/browser/product.mjs:289; product.mjs in Chromium and Firefox -> OK
- Implemented: finding 12, the second try after a held file runs the copy that Settings, Apps runs, not the one of the archive, in 4af2dd5 at tests/windows.ps1:226; tests/windows.ps1 on a Windows of its own registry branch -> OK

## Done-when check:

- Candidate: 47379bf26420f4398cbb58936e275eb4af82d6f4

1. [PASS] Make a ZIP for GNOME in `tools/packs.py` with both pictures and `install/gnome.sh`, which copies them, writes the background file with their place, sets both, and with `--remove` takes everything away. -> `gh run view 51942803718` (release of 4fd8ec4, which ran `systems.yml` on the files that were then published; main at the same commit was green too) -> GNOME 46 and the newest green: Lumen is in the list of Settings by its name, all eight designs show light and dark compared with the originals; `tests/gnome.sh` -> 0 faults: both backgrounds from before after two designs, 36 writing lines killed 50 times, GNOME silent at each of 24 questions, each setting chosen later stays, six broken archives refused, full disks of seven sizes, files of others stay, filled and empty
2. [PASS] Make a `.heic` for macOS with the `apr` appearance tag in `tools/packs.py`. -> `python3 -m unittest tests.test_packs` -> OK: the tag read back names both pictures and each is within 1.5 levels of its original; `tests/mac.sh` in run 51972990155 -> macOS 15 and macOS 26 green: System Settings, Wallpaper, Add Photo, Choose, the file, by mouse and keyboard as `docs/use.md` says, for all eight designs one after the other, each light, dark and light again; the wallpaper of Apple from before pressed again in the same window is there as at the start, and stays when the files are deleted
3. [PASS] Make a ZIP for Windows with both pictures, a `.themepack` for each light, and `install/windows.ps1`, which changes them when Windows says that the app colour changed, starts at sign-in, and with `-Remove` takes everything away; `Use.cmd` and `Remove.cmd` do it with a double click, and Settings, Apps lists it. -> `gh run view 51942803718` (release of 4fd8ec4, which ran `systems.yml` on the files that were then published; main at the same commit was green too) -> Windows 11 (26200) and Windows Server 2025 green: every theme pack with picture and colour, a saved theme back, every design both ways through `Use.cmd`, started by Explorer from the list of the sign-in, ends when another wallpaper is chosen, taken away by the line of Settings, Apps; `tests/windows.ps1` on an account without administrator rights there, and here -> 0 faults: every line that writes killed in both directions, and the copy of the program after 0, 40, 9000 and 15000 characters (626 right), values with kind or absence, refusals, full disk, held files, files of others. A true sign-out is not possible on these machines: Explorer is started again with the marks of its session taken away. The repair of the copy is in 47379bf, green on both in run 51972990155, and goes out as 1.2.1
4. [PASS] Put the packs into the release, into `release.json` and on each design's row of the website, each with its system and its size, as links that need no JavaScript. -> `python3 -m unittest tests.test_release` -> OK on main at 4fd8ec4: only files of a whole public release, no row for a release without them; `tools/browser/product.mjs` on a site with eight designs in Chromium, Firefox and WebKit -> 0 faults each; the live website -> 24 links, and in each of the three browsers six files loaded by keyboard and by touch have the checksum of `SHA256SUMS`; 34 public files -> byte for byte the artifact that the systems used
5. [PASS] Sign where the files come from: `.github/workflows/release.yml` has GitHub attest each file of the release, without a key of our own, and `docs/use.md` says how to verify it. -> `gh attestation verify --repo rizonesoft/ImpossibleWallpapers --signer-workflow .../release.yml` -> 34 of 34 files of 1.2.0 from the public address accepted; a changed byte, `SHA256SUMS` of 1.1.0 and a right file asked for `tests.yml` refused; the archive of Lumen of 1.1.0 is the same file as in 1.2.0 and accepted with it; `docs/use.md` has the command

Checkpoint: `python3 -m unittest tests.test_packs` -> OK, and a pack that names a picture which is not in it fails there; `systems.yml` green on all six desktops, and red on all six with Strata changed over, naming Strata alone (run 51902164829).

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T15:22:28Z
- Candidate: d6fe91ff59e0a8448fd0b9ad591cf92986c90dca
- Effort: low
- Lenses: plan-delivery, record, excellence
- Lines: 56
- Digest: 6ca8dadcc8a25b0f

## Part 1. Completeness

The candidate has gaps in interrupted Windows installation recovery and evidence for the documented macOS workflow.

1. **present**. Pack generation, original-picture identity, appearance metadata and rejection of incorrect packs. `tests/test_packs.py:77,105,115`.
2. **present**. GNOME installation, appearance switching, persistence, removal and preservation of subsequent wallpaper choices. `install/gnome.sh:23-38,59-73,99-125`, `tests/gnome.sh:92-99,186-203`.
3. **present**. macOS appearance switching and restoration of the previous desktop through the native API. `tests/mac.sh:54-69`.
4. **missing-in-scope**. The documented macOS installation and restoration steps have no demonstrated end-to-end execution. `docs/use.md:73-77`, `tests/mac.sh:35-37,57-68`.
5. **present**. Windows launchers, appearance monitoring, startup registration, unsupported-background refusal and restoration. `install/windows.ps1:74-119,134-151,184-200`.
6. **missing-in-scope**. Windows Settings removal can invoke an incomplete copy of the installer after an interrupted design replacement. `install/windows.ps1:157-176`.
7. **missing-in-scope**. Windows interruption tests omit termination during the installer file copy. `tests/windows.ps1:140-154`.
8. **present**. Website download names, sizes, keyboard and touch operation, help and script-independent links. `tools/website.py:66-69`, `tools/browser/product.mjs:289`.
9. **present**. Release integration, system checks before publication, attestations and published-file readback records. `.github/workflows/release.yml:90-118`, `docs/reviews/01-wallpapers/D01-T01-s9.md:157-160`.
10. **missing-in-scope**. The completion record awards the macOS workflow a broader pass than its cited automation demonstrates. `docs/reviews/01-wallpapers/D01-T01-s9.md:155`.

The release and desktop results above are recorded evidence. I inspected the pinned candidate and its tests without rerunning the external desktop jobs.

## Part 2. Excellence

COMPETITOR: GNOME 46 Settings, Appearance

GNOME provides native wallpaper selection and light/dark appearance controls through its [Appearance settings](https://help.gnome.org/gnome-help/look-background.html). Its bundled paired wallpapers provide a particularly strong comparison for the GNOME experience.

1. **P3, out-of-scope**. GNOME installation requires extracting a ZIP, opening a terminal and entering a command. A bundled paired wallpaper needs one selection once Appearance is open. Target one graphical selection after downloading, with zero terminal commands.
2. **P3, out-of-scope**. Removal likewise requires retaining or reacquiring the script and entering a command. Target a keyboard-accessible graphical removal action with restoration available in the same interface.
3. **P3, in-scope**. Every design repeats the accessible help-link name `how it works` at `tools/website.py:67`. The download links identify their design, while the help links lose that context in a screen reader's links list. Target eight independently identifiable help links.

Actual switching latency, large-file processing time, screen-reader traversal, contrast, scaling, reduced motion and comparative crash recovery could not be established from this read-only inspection. Windows also depends on an external appearance schedule, as `docs/use.md:58` discloses. The section explicitly promises appearance following, so that scheduling limitation is outside its acceptance contract.

## Gap list

1. **P1.** Windows Settings can select a partially copied removal script. `missing-in-scope`  
   Class: unpublished-installer-copy  
   Path: A user replaces an installed design and PowerShell is terminated while copying `windows.ps1`. The user then removes the product through Settings.  
   Evidence: traced `install/windows.ps1:157-163,175-176`. The new directory enters `Pieces` before the script is copied directly to its final name. The existing uninstall command searches newest first and executes the first existing script without checking completeness or falling back. An incomplete script can prevent restoration and cleanup. Target successful Settings removal after interruption at any byte of the copy.
2. **P2.** Windows interruption coverage misses partially written installer files. `missing-in-scope`  
   Class: installer-copy-interruption-coverage  
   Path: The same interrupted replacement leaves a truncated script that the existing line-boundary tests cannot produce.  
   Evidence: traced `tests/windows.ps1:140-154` and `install/windows.ps1:163`. The harness injects exits at statement boundaries. Target a regression that leaves a partial destination script during replacement and executes the registered uninstall command.
3. **P2.** The documented macOS Settings workflow remains unproved. `missing-in-scope`  
   Class: macos-documented-workflow-proof  
   Path: A macOS user follows Add Photo, changes designs and restores the earlier wallpaper through System Settings.  
   Evidence: traced `docs/use.md:73-77`, `tests/mac.sh:35-37,57-68`. Installation and restoration use `NSWorkspace`. Only the Automatic selector receives Settings interaction. Target one recorded execution of the documented installation, replacement and restoration route on each supported macOS test version.
4. **P2.** The macOS completion record overstates the demonstrated workflow. `missing-in-scope`  
   Class: macos-documented-workflow-proof  
   Path: The section is accepted using the recorded desktop run as proof that the published instructions were followed.  
   Evidence: traced `docs/reviews/01-wallpapers/D01-T01-s9.md:155` against `tests/mac.sh:58-68`. The cited run demonstrates programmatic selection and restoration. Target evidence identifying the actual Settings actions before awarding the full workflow pass.
5. **P3.** GNOME installation requires a terminal. `out-of-scope`, Wallpapers desktop integration domain. Target one graphical selection and zero terminal commands.
6. **P3.** GNOME removal requires a terminal and an available script. `out-of-scope`, Wallpapers desktop integration domain. Target one accessible graphical removal action.
7. **P3.** Repeated help links lack design-specific accessible names. `in-scope`, `tools/website.py:67`. Target eight independently identifiable help links.

LENS plan-delivery: findings
LENS record: findings
LENS excellence: findings
HIGHEST: P1
COMPLETION: gaps

- Implemented: gap 1, the program comes first and under the name of a picture, and gets its own name only when it is whole, so Settings finds a whole one or the older one, in 47379bf at install/windows.ps1:163; tests/windows.ps1, 626 right and 0 faults -> OK
- Implemented: gap 2, a run is ended after 0, 40, 9000 and 15000 characters of the copy, then Settings or another design has to bring all back, and with the older program 3 of these were wrong, in 47379bf at tests/windows.ps1:187; tests/windows.ps1 -> OK
- Implemented: gap 3, each design is added in System Settings with mouse and keyboard as the guide says, Add Photo and Choose and the file, seen light and dark and light, and the wallpaper of Apple from before is chosen again by its tile, in 47379bf at tests/mac.sh:54; tests/mac.sh on macOS 15 and macOS 26 in run 51971589584 -> OK
- Implemented: gap 4, the record of the second item names what was pressed in the Settings, in 0a3b4fc at docs/reviews/01-wallpapers/D01-T01-s9.md:155; read against tests/mac.sh -> OK
- Implemented: gap 7, each help link is called by its design, in 47379bf at tools/website.py:67; product.mjs in Chromium, 0 faults -> OK
- Filed: D01 T01 §10 (gap 5) because the page of a design is where its pack is taken, and a new item there asks for a pack that is used without typing
- Filed: D01 T01 §10 (gap 6) because the same item asks for the way back without typing

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T16:38:23Z
- Candidate: 500ccfeae4d61eb675fa303e96263c11dce8bfb4
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 38
- Digest: c3c3101b8532f7b5

1. **closed.** Windows Settings can no longer select a partially copied installer.
   Class: unpublished-installer-copy
   The script receives its executable name only after copying finishes at `install/windows.ps1:163-165`. Settings searches for that name at `install/windows.ps1:178-179`. The implementation record at `docs/reviews/01-wallpapers/D01-T01-s9.md:230` identifies `47379bf` and 626 passing checks.

2. **closed.** Interrupted installer copies have regression coverage.
   Class: installer-copy-interruption-coverage
   `tests/windows.ps1:187-200` interrupts four copy lengths and checks both Settings removal and replacement. `docs/reviews/01-wallpapers/D01-T01-s9.md:231` records the passing repair and three failures against the earlier installer.

3. **closed.** The documented macOS workflow is exercised.
   Class: macos-documented-workflow-proof
   `tests/mac.sh:54-77` uses Settings to add each design, verifies both appearances and restores the previous wallpaper. `docs/reviews/01-wallpapers/D01-T01-s9.md:232` records passing execution on macOS 15 and 26.

4. **closed.** The macOS completion record identifies the demonstrated actions.
   Class: macos-documented-workflow-proof
   The corrected evidence exists in `0a3b4fc` at `docs/reviews/01-wallpapers/D01-T01-s9.md:155` and matches the Settings workflow. The implementation record is at `docs/reviews/01-wallpapers/D01-T01-s9.md:233`.

5. **closed.** Graphical GNOME installation is filed.
   `docs/reviews/01-wallpapers/D01-T01-s9.md:235` assigns it to §10, which resolves with exit 4 and explicitly covers installation through Files at `todo/01-wallpapers/TODO-01-wallpapers.md:361`.

6. **closed.** Graphical GNOME removal is filed.
   `docs/reviews/01-wallpapers/D01-T01-s9.md:236` assigns it to the same resolved section. `todo/01-wallpapers/TODO-01-wallpapers.md:361` requires graphical removal and restoration of both backgrounds.

7. **closed.** Help links have design-specific accessible names.
   `tools/website.py:67` supplies the names, `tools/browser/product.mjs:266-267` checks them, and `docs/reviews/01-wallpapers/D01-T01-s9.md:234` records the passing result.

8. **P3.** macOS test cleanup deletes unrelated HEIC files.
   Class: macos-unscoped-picture-cleanup
   `tests/mac.sh:67` copies individual design files, but `tests/mac.sh:76` deletes every HEIC in Pictures. The hosted runners at `.github/workflows/systems.yml:78-79` limit the exposure. Cleanup should remove only files created by this test.

The §9 contract at `todo/01-wallpapers/TODO-01-wallpapers.md:303` is unchanged across the repair. The checklist addition belongs to §10. The supplied green gates cover the repaired code, which is unchanged after `47379bf`.

LENS adversarial: findings
LENS integration: clean
LENS plan-delivery: clean
LENS record: clean
HIGHEST: P3
RECURRING: none
RECONCILIATION: gaps

- Implemented: gap 8, the files go into a folder that the test makes, one that is there already ends it, and only that folder is deleted, in 54a6194 at tests/mac.sh:66; tests/mac.sh on macOS 15 and macOS 26 in run 51976633657 -> OK
