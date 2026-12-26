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
9. To reverse it: take `tools/packs.py`, `install/`, `systems.yml` and the row on the website away. Published releases stay.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T02:03:14Z
- Candidate: bba500dd068800d2dcfb3c5fa3a15fa67aaf02a8
- Effort: medium
- Lenses: plan
- Lines: 32
- Digest: 58e4485745be28e6

1. **P1.** GNOME removal can destroy the user's previous wallpaper choice. Path: A user with custom light and dark backgrounds installs a design and removes it. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:312,322`. The acceptance criterion permits restoring the system default. Require saving and reading back both previous background settings, restoring only values still owned by the installation, and testing custom backgrounds, subsequent user choices, reinstallations and removal.

2. **P1.** The threat model omits ordinary installation failures and external input. Path: A downloaded archive is incomplete, an installed picture is missing, a destination is locked, or the disk fills halfway through installation or removal. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:312,322-324`. Add these conditions explicitly. Require validation before changing settings, recoverable writes, preservation of the original settings until successful recovery, actionable errors and interrupted-installation and removal tests on every applicable platform.

3. **P1.** Windows automatic switching has no defined lifecycle or end-to-end proof. Path: A user installs the pair, signs out, signs back in, resumes from sleep or changes appearance while the watcher is stopped. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:317,324-325,329`. Specify initial appearance detection, per-user startup, exactly one watcher, missed-change recovery, persistent ownership checks before every change and complete shutdown on removal. Exercise the real PowerShell 5.1 installation and desktop across these transitions. An isolated registry test cannot establish that the watcher works.

4. **P1.** The Windows theme files bypass the restoration contract. Path: A user opens one of the supplied `.themepack` files directly, replacing an existing wallpaper and colour configuration. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:312,324`. Define how direct theme installation preserves and restores the previous configuration, distinguish static themes from automatic installation, and test both entry paths with pre-existing settings and subsequent user changes.

5. **P1.** macOS has no restoration or removal requirement. Path: A user selects the HEIC, later wants the previous wallpaper back or removes the downloaded file while it remains selected. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:312,319,323`. Specify a durable installation location, the supported means of remembering and restoring the previous selection, safe removal and preservation of a later choice. Verify the complete reverse path on macOS.

6. **P1.** The release pipeline currently rejects the proposed assets. Path: Publishing 1.2.0 adds the HEIC and platform ZIPs to the ordinary release. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:318,320,325`, `tests/open_release.py:25-39`, `tools/release.py:270-285`. The archive test requires exactly the existing ZIP set, attempts archive extraction for every checksum entry, and public release discovery accepts ZIP names only. Explicitly extend generation, independent inventory validation, format-specific inspection, checksums and public release discovery. Test the complete expected design-by-platform inventory, including missing, extra and mismatched assets.

7. **P1.** Platform proof is not bound to the files published. Path: The systems workflow builds its own packs successfully while the release job uploads different or defective bytes. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:317,325,329`, `.github/workflows/release.yml:47-66,90-114`. Require all system jobs to consume the same release artifact, make publishing depend on their success, and compare every public download against its tested digest. Demonstrate that a substitution between build and publication fails.

8. **P1.** The checkpoint can accept the wrong design or reversed appearances. Path: The maker packages another design's valid pair, swaps day and night, or selects a smaller web cut. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:316-317,322-325,329`, `AGENTS.md:13`. Opening a pack and detecting duplicate light pictures does not establish identity, resolution or correct mapping. Require independent comparisons against the manifest originals for every design and appearance, including actual desktop output and the HEIC fidelity threshold. Add negative cases for swapped, cross-design and undersized pictures.

9. **P2.** Supported platform versions are missing from the proof. Path: A user runs macOS 14, GNOME 45 or Windows 11 with its built-in PowerShell while the newest hosted runner passes. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:312,317,322-324,329`. Require evidence on the minimum supported versions and current versions, with an interactive desktop capable of demonstrating actual wallpaper changes. Specify how unavailable hosted environments receive equivalent real-system verification.

10. **P2.** The website downloads are treated as having no user interface. Path: A visitor uses a keyboard, screen reader, phone or browser without JavaScript to find and download a platform pack. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:311,325`, `design/SPEC.md:9-18`, `tools/website.py:65-72`. Correct the surface classification for the download changes. Require accessible design-specific and platform-specific names, sizes, installation guidance, visible focus, touch operation, both appearances and both specified widths. Browser-test every link without JavaScript, including an older release without packs and a design awaiting publication.

11. **P2.** Attestation proof covers only one archive. Path: A release contains attested ZIPs alongside an unattested HEIC or another executable installer archive. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:326`, `.github/workflows/release.yml:94-95`. Require the necessary workflow permissions, verification of every published asset against the expected repository and release provenance, and failures for missing attestations, changed bytes and incorrect provenance.

12. **P2.** The installation guide can pass without teaching recovery. Path: A user downloads the Windows ZIP, encounters a script execution refusal or unsupported wallpaper mode, or wants to switch designs and uninstall later. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:319,322-326`, `docs/use.md:31-45`. Require platform-specific prerequisites, exact installation and removal steps, an observable success check, refusal explanations, recovery instructions and verification of the restored wallpaper. Follow the published instructions from a clean standard-user account through installation, switching and removal.

13. **P2.** The publication step omits mandatory version and release-note preparation. Path: The release workflow receives the proposed `v1.2.0` tag against the existing 1.1.0 metadata. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:320`, `family.json` version field, `tools/release.py:67-78`, `.github/workflows/release.yml:32-37`. Add the version bump and matching dated changelog entry before tagging, and require the existing tag validation to pass.

14. **P3.** The automatic installation experience lacks a competitive usability target. The strongest Windows alternative is [Auto Dark Mode](https://github.com/AutoDarkMode/Windows-Auto-Night-Mode). At `todo/01-wallpapers/TODO-01-wallpapers.md:324-325`, require one clearly identified automatic setup path with the correct initial appearance, immediate confirmation of the active design, a concise status command and an equally discoverable removal command. Verify that a first-time user can complete the process without editing configuration or choosing individual pictures.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

- Planned: gap 1, install/gnome.sh keeps both backgrounds from before and gives them back, a later choice stays, two designs and a killed run are tried, in 472d3ae
- Planned: gap 2, the threat model names a half archive, a missing picture, a full disk, a held file and a killed run, and each ends with a sentence or a next run that ends well, in 472d3ae
- Planned: gap 3, the program starts at sign-in, catches up a colour that changed while it did not run, runs once and ends with -Remove, on the registry branch and on the real desktop of GitHub, in 472d3ae
- Planned: gap 4, a theme pack is one light for whoever wants only that, Windows keeps the theme from before in its own list, and docs/use.md says to save it first and how to choose it again, in 472d3ae
- Planned: gap 5, macOS has no program of ours, so going back is choosing the picture from before, which is tried on the newest macOS, and docs/use.md says to keep the file in Pictures, in 472d3ae
- Planned: gap 6, generation, SHA256SUMS, release.json and tests/open_release.py know the three kinds, and missing, extra and wrong files are refused, in 472d3ae
- Planned: gap 7, systems.yml takes the files that release.yml built, publishing waits for it, and each public file is compared with the one that was tried, in 472d3ae
- Planned: gap 8, each pack is compared with the originals of its own design in the manifest, and changed lights, another design and a small picture are refused, in 472d3ae
- Planned: gap 9, the threat model names versions that can be tried: Windows 11 24H2 by the same build on GitHub, macOS 15 and newest, GNOME 46 and newest; macOS 15 needs one choice in a menu, which docs/use.md says, in 472d3ae
- Planned: gap 10, the section has a surface now, with links that need no JavaScript, names for a screen reader, both widths and both lights in the browser check, in 472d3ae
- Planned: gap 11, every file of the release is attested and verified against this repository and its workflow, and one without is refused, in 472d3ae
- Planned: gap 12, docs/use.md has the way in, to another design and back for each system, and each is followed as written, in 472d3ae
- Planned: gap 13, the version and its notes are a step of their own before the tag, in 472d3ae
- Planned: gap 14, the program says what it did, which design is there and how to take it away, and a command for the state alone would tell nothing more, in 472d3ae
