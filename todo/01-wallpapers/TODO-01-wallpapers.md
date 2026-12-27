---
schema_version: 1
id: wallpapers
domain: 01-wallpapers
status: active
title: "TODO-01 -- Impossible Wallpapers"
---

# TODO-01 -- Impossible Wallpapers

> **Goal:** The desktop backgrounds of Impossible OS are sharp on every screen, come in pairs, are free to use, and are the same files wherever they are shown.

> **Current state:** Measured 2026-12-23. Five designs (Silk, the default; Vesper; Tideglass; Faultline; Strata) stand in `wallpapers/` for the day and for the night at 2560 x 1440, with four cuts each in `web/`, all named by `manifest.json` and made by `tools/cuts.py`. The website (`site/`, `tools/website.py`), the guides, the README, the drift check and its workflows are there. The history came with them from Impossible Brand, which still holds its copy until every importer has switched. Impossible OS and Impossible Fonts take the pictures from Impossible Brand today.

## Inputs

- Operator, 2026-12-23: a public repository for the wallpapers with the treatment of the other repositories, an interactive website, drift protection, and imports by Impossible OS and every program.
- `design/SPEC.md`: the page and the rules of a picture.
- `docs/quality.md`: what a wallpaper has to pass and what the first look found.
- Impossible Brand's drawing rules for the logo and the colours.

## Outcome

- Every design is sharp on a 4K monitor, a laptop, a tablet and a phone, by day and by night.
- Anyone tries and takes the pictures on `wallpapers.impossibleos.co`, and every system can change them with the day.
- What Impossible OS and the websites show is the file that is here.

**Adjacency:** all=not-applicable (pictures and a website; nobody keeps records in it)

**Adjacency rationale:** No user data is kept here. The choice of a wallpaper is a setting of Impossible OS and is planned there.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Outside review of the first version | -- | [x] |
| 2 | §2 | Releases with a version and checksums | §1 | [x] |
| 3 | §3 | Views of a desktop, measured for every design | §1 | [x] |
| 4 | §4 | Room for originals at 4K, and tools that compare and show | §3 | [x] |
| 5 | §5 | Room for tall pictures, made for phones | §4 | [x] |
| 6 | §6 | Aurora, light over a dark horizon | §4, §5 | [x] |
| 7 | §7 | Origami, folded planes of one sheet | §4, §5 | [x] |
| 8 | §8 | Lumen, the impossible logo as light | §4, §5 | [x] |
| 9 | §9 | Pictures that follow the day | §4 | [x] |
| 10 | §10 | Page of its own for every design | §5, §9 | [x] |
| 11 | §11 | Answers of Impossible OS and Brand, and the traces of a red run | §18 | [ ] |
| 12 | §12 | Picture for shared links on GitHub | -- | [ ] |
| 13 | §13 | Repairs of the shared tools, adopted | §1 | [x] |
| 14 | §14 | Originals at 4K for the first five designs | §4 | [ ] |
| 15 | §15 | Phone pictures for the first five designs | §5 | [ ] |
| 16 | §16 | Windows by the sun, without another program | §9 | [ ] |
| 17 | §17 | GNOME: a design in Appearance with one press | §10 | [ ] |
| 18 | §18 | Who uses the wallpapers, each copy compared | §13 | [x] |

## 1. Outside review of the first version

> **Started:** 2026-12-24T19:50:18Z

**Corrected 2026-12-24:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-24T19:50:00Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s1-chain1.md`.

The first version (2026-12-23) was built in one go: the website, the guides, the drift check, the workflows and the copy of the site kit in `tools/common/`. This section has it read by the pinned reviewer and repairs what it finds, before anything is built on it. Codex read all four new repositories once on 2026-12-23 (40 findings); the true ones about the code were repaired the same day and those about the plan are in the sections below, so this section reads the state after that.

**Corrected 2026-12-24:** `tools/drift.py` has 8 lines and `tools/readme.py` 22: the code they run stands in `tools/common/`, which Impossible Icons owns and `drift.yml` copies back from there, so a repair of it made here would be undone. The items named only the files here and said nothing of the owner. They now name both, say who repairs what, and say where each record stands. The first plan review (kept in `D01-T01-s1-chain1.md`) asked for a wider threat model, proofs of refused input and of cut-off writes, the shared menu and the downloads in the browser, and no planted fault on `main`: the planted red test and the planted drift are replaced by runs that happened, bound to the same workflow files.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** The tools run on Linux (WSL and GitHub's runner) with Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk or a refused write leaves each old file whole, ends with an error, and the next run completes what is missing. Files of other repositories and answers of GitHub are input from outside and are checked before use; an answer that does not come is reported as unknown, never as agreement. Files of this repository are regular files, without links; people who may push here are trusted, but slip: a broken `manifest.json` or a picture that is damaged, cut short or no JPEG is refused by name, without a traceback. The website runs in Chromium, Firefox and WebKit, by mouse, keyboard and touch; the part of an address after `#` is input from outside; a picture may come late, in another order or not at all; storage and full screen may be refused; scripts may be off.

**Record:** `docs/reviews/01-wallpapers/first-version.md` names the commit that was read and every file each read covered, and holds every finding: a number, the file and line, `true` or `false`, the evidence, and for a true one the commit or the request that repairs it. A finding of the browser names the page, width, light, engine and action and the command that shows it again. Repaired and only requested are two lists.

**Build order:**

1. Read `tools/`, `site/`, `tests/`, `docs/` and `.github/workflows/` with `scripts/review-dispatch.py`, look at every page and use every control. Done when: each finding stands in `docs/reviews/01-wallpapers/first-version.md`, true or false.
2. Repair each true finding at its source: one of this repository here, one of `tools/common/` in Impossible Icons through `helio ask impossible/icons`. Done when: every blocking finding of this repository has a test that failed first, and each request holds the finding, a way to see it and the test it needs.

- [x] Give the pinned reviewer the whole of `tools/website.py`, `tools/cuts.py`, `tools/readme.py`, `tools/common/shell.py`, `tools/common/readme.py`, `tools/common/drift.py` and `tools/common/issue.py` with the promises of `README.md` and `family.json`. Done when: `docs/reviews/01-wallpapers/first-version.md` names the commit and these files as read, and each finding as true or false with its evidence. Cheaper substitute: a review of the last diff alone.
- [x] Give the pinned reviewer `site/`, `tests/`, `tools/browser/product.mjs`, `tools/common/browser/check.mjs`, `tools/common/site/`, the four guides of `docs/` that `family.json` lists, and `.github/workflows/`, with `design/SPEC.md`. Done when: the record holds the same for them. Cheaper substitute: the code of the tools alone.
- [x] Look at every page of a fresh `build/site` at 390 and 1280 pixels, light and dark, made with `node tools/common/browser/check.mjs build/site --all --every --pictures build/pictures`, and once more after the repairs. Done when: the record names each picture as looked at, first and after the repairs, with the first page in Firefox and WebKit and at 800 pixels besides; each visible fault is a finding; and the check exits 0 in three engines after the repairs. Cheaper substitute: the check alone, without looking.
- [x] Use every control of `site/walls.js` by keyboard, mouse and touch: the line, the designs, the desktop, both kinds of address, full screen and its close for both lights and for each picture of a design, with full screen allowed and refused, pictures that come late, fail or come in another order, and names after `#` that every object has, such as `constructor`. Done when: the record says for each what `design/SPEC.md` promises and what was seen, with the focus afterwards, and each difference is a finding with a test in `tools/browser/product.mjs`; a design whose picture fails leaves the old pair, its name, its download and its address, says so to a screen reader, and can be chosen again. Cheaper substitute: reading the script.
- [x] Compare every download of `build/site` with `manifest.json` by design, light and size, and the names, the pictures and the licence in `download/impossible-wallpapers.zip`. Done when: a test in `tests/test_wallpapers.py` counts 40 links and finds behind each the picture its label names, and in the archive the ten originals, the licence and nothing else. Cheaper substitute: links that answer.
- [x] Use the shared header of `tools/common/site/frame.js`: the menu at 390 pixels, light and dark kept after a reload, with storage refused, and every page with scripts off. Done when: the record says what was seen for each, with the focus and the name each control has. Cheaper substitute: the first page alone.
- [x] Break each promise of `family.json` on purpose in a scratch clone: a changed copy, a deleted one, an old README, an old family, a changed and a lost picture, an old page, another description on GitHub, a dead address of the family, and a source that does not answer or answers nonsense. Done when: the record has every row of `family.json` with the state `tools/drift.py` gave it; those with a source are the same as before after `--repair`; the others are named and left; and a source without a right answer changes nothing and reads `unreachable` or is refused. Cheaper substitute: reading the code.
- [x] Refuse broken input by name in `tools/cuts.py` and `tools/website.py`: a manifest that is no JSON, one without a field, with a wrong type, with two designs of one name, with a default that is not there or with half a focus; a PNG named `.jpg`; and a JPEG that is cut short or damaged, also when the manifest has its digest. Done when: tests in `tests/test_wallpapers.py` run the check, `--write` and the build with them and find the fault named, exit 1 or 2, no traceback, and every old file unchanged, also when only the last design is wrong; `requirements.txt` installs Pillow, so none of them is skipped on GitHub. Cheaper substitute: a traceback that happens to stop the run.
- [x] Cut off the writes of `tools/cuts.py --write` before each `replace`, and refuse one as a full disk does. Done when: a test in `tests/test_wallpapers.py` changes the focus of a design, breaks off at a cut, at the last cut and at the manifest, and finds every old file whole or new, an error, and a second run that ends in 50 pictures that match. Cheaper substitute: reading the code.
- [x] Repair every other true finding about files of this repository, with a test in `tests/` or `tools/browser/product.mjs`. Done when: every P1 and P2 has a test whose own assertion fails without its repair, quoted in the record, and every P3 is repaired or is a section made with `add-todo`. Cheaper substitute: a list of known faults.
- [x] Ask Impossible Icons with `helio ask impossible/icons` for every true finding about `tools/common/`: its cut-off writes, answers that are nonsense, the untested `main()` of `tools/common/issue.py`, and the four pages at once of `tools/common/browser/check.mjs` among them. Done when: the record names the message of each request; one that is answered is adopted with `python3 tools/drift.py --repair` and seen to work here; one still open is a section made with `add-todo` with the Need `third-party`, and the record says that its promise does not hold yet. Cheaper substitute: a repair in the copy, which the next look undoes.
- [x] Prove with runs that happened that a red test holds the site back. Done when: the record links a red run of `tests.yml` on a `main`, the run of `pages.yml` for the same commit whose job `which` was skipped by its condition, and the next site that was published, which part of the tests failed, and that `.github/workflows/pages.yml` had the same bytes there; a repair that changes its condition or its choice of a commit is tested in `tests/` and seen in its first run here. Cheaper substitute: a run on this computer.
- [x] Prove that `.github/workflows/drift.yml` repairs a difference, tests it, publishes it and reads it back. Done when: the record links run 51646317915 with the commit it made and its nine jobs, says which of `drift.yml`, `pages.yml`, `tests.yml` and `tools/common/` changed since, and links the first run of `drift.yml` after the push when one did. Cheaper substitute: a dry run here.
- [x] Commit: `review: faults of the first version repaired`

**Test checkpoint:** `bosun run -- python3 -m unittest discover -s tests` exits 0, `python3 tools/website.py --out build/site` followed by `bosun run -- node tools/common/browser/check.mjs build/site --all --every` exits 0, and `python3 tools/drift.py` names every row of `family.json` but the website `in step`, none `unreachable`. After the push `python3 tools/drift.py --built build/site --live-only --wait 900` exits 0. Each new test fails by its own assertion when its production change is reverted (the record quotes both results).

> **Verified:** 2026-12-25 | §1 | df45d54ae90d91522f05f8085cb7a3e31aa18dcb
> **Review:** `docs/reviews/d01-t01-s1.json`

## 2. Releases with a version and checksums

> **Started:** 2026-12-24T22:06:44Z

Who installs or imports the wallpapers by hand needs one file with a version. A release on GitHub holds the archives, `SHA256SUMS` and the notes; the website offers the newest one. Importers go on naming a commit.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** The tools run on Linux (WSL and GitHub's runner) with Python 3.13 or newer; the archives are opened on Windows, Mac and Linux. One release runs at a time (`concurrency` of the workflow) and one person writes here at a time; `drift.yml` pushes to `main` too, never forced. A run killed at any point leaves the old files whole, and at most a draft that nobody sees and the next run replaces. The repository holds no links, and a path that leads outside is refused. Answers of GitHub and files that come back are input from outside and are compared before use; the token goes to the two hosts of GitHub's interface and to no address it sends to. A tag may be moved while a release runs. People who may push here are trusted, but slip.

**Build order:**

1. Build the archives with `tools/release.py`. Done when: two builds give the same bytes.
2. Publish with `.github/workflows/release.yml` on a version tag. Done when: the release and the website offer the same files.

- [x] Write `tools/release.py --out build/release`: one archive of all originals, one for each design with every size, each with the licence, and `SHA256SUMS` over all; it checks `manifest.json` first and refuses a folder that exists or is not under `build/`. Done when: `tests/test_release.py` finds two builds of one commit equal byte by byte; the names of the archives, the names in each, every digest and the licence equal to a list it makes from `manifest.json` itself, so a picture, a size or an archive that is missing, doubled, added or changed fails; `SHA256SUMS` names each archive once; a wrong picture, a full disk and a folder that exists leave everything as it was; and `tests/open_release.py` unpacks the very files of the release with the system's own program on Windows, Mac and Linux and compares names and bytes. Cheaper substitute: an archive GitHub makes of the whole repository.
- [x] Keep the version in `family.json` and the notes in `CHANGELOG.md`; refuse in `tools/release.py --check` a tag other than `v` and the version, a version that is not three numbers, a newest entry of another version, an entry without a real date or text, and versions that are double or not in the order of their numbers. Done when: `tests/test_release.py` gets exit 1 and the fault by name for each, and the job `check` of `.github/workflows/release.yml` runs it first, together with the question whether the commit is on `main`. Cheaper substitute: a version typed by hand in three places.
- [x] Publish from `.github/workflows/release.yml` on a tag, after `tests.yml` of the same commit: a draft, every file, the text and the tag read back, then public. The files that were opened on the three systems are the ones that are published. Every job works on `github.sha`, and the tag has to name that commit before the draft, before it is public and after. The token goes to `api.github.com` and `uploads.github.com` only, and not along with a redirect. Done when: `tests/test_release.py` reads the jobs, their order, rights and commit out of the workflow, and plays GitHub with a changed, a missing, a double and a strange file, a moved tag, an old draft, a draft of a person, an address of a strange host, an answer that breaks off at the upload and at the publication, and a release that is public already; nothing wrong becomes public, the draft of a person and a public release stay as they are, and a second run ends in one right release; and the files of the first real release have the digests of `SHA256SUMS`. Cheaper substitute: an upload that is not read back.
- [x] Offer the newest release on the front page and in `README.md`: version, date, a link that downloads the archive of all originals with its size, `SHA256SUMS`, and the page with the notes and the archives of the designs. Both are made from `release.json`, which the row `release` of `family.json`, before the row `readme`, compares with GitHub; `.github/workflows/drift.yml` looks after each release and every six hours, so a push that came first is repaired by the next look or by `gh workflow run drift.yml`. The address `download/impossible-wallpapers.zip` stays and always holds the pictures of the page. Done when: `tests/test_release.py` sees a stale `release.json` named by `tools/drift.py` and put right with the README in one `--repair` that `tools/repairs.py` lets through, a second look finds nothing, a broken answer or a release without its files changes nothing, and without a release the page says nothing; `tools/browser/product.mjs` finds the links in sight at 390 pixels and reachable by keyboard; and the archive behind the link of the published page has its digest in `SHA256SUMS`. Cheaper substitute: a link to the list of releases.
- [x] Say in `CONTRIBUTING.md` how a release is made, how a run that failed is started again, and that a public version is never changed: a wrong one is followed by the next version. Done when: each case of the tests has its sentence there. Cheaper substitute: a link to the documentation of GitHub.
- [x] Publish 1.0.0 after the commit with the tools is on `main` and its tests and website are green. Done when: a tag that is not the version ended in a red run that published nothing, and is taken away again; the run of `v1.0.0` is green on three systems; the same run started again leaves the release as it was; and `sha256sum -c SHA256SUMS` passes on the files downloaded from the public address. Cheaper substitute: a draft.
- [x] Commit: `release: archives with a version and checksums`

**Test checkpoint:** `python3 -m unittest tests.test_release` exits 0 and fails when a picture is left out of an archive; the runs of the release on GitHub, the red one, the green one and the repeated one, are linked in `docs/reviews/01-wallpapers/D01-T01-s2.md`.

> **Verified:** 2026-12-25 | §2 | 427656574aa3acf5b81ea3d715c9e204c3123710
> **Review:** `docs/reviews/d01-t01-s2.json`

## 3. Views of a desktop, measured for every design

> **Started:** 2026-12-25T00:46Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T00:01:58Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s3-chain1.md`.

Impossible Brand proved the first five designs with the drawing code of Impossible OS. Here the proof is made again without that code, so that every new design gets it on every push. Whoever draws icons on a picture reads from `manifest.json` which colour of label can be read there.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13 or newer, and Pillow and numpy as `requirements.txt` pins them. Pictures are read from this repository only, also those that are named by hand. A JPEG with a side over 8192 is refused by its header, before memory is taken for its pixels; damage is found while it is decoded, and refused too. The repository holds no links. One run writes at a time. A killed run, a full disk or a refused picture leaves each file whole, old or new; when `docs/quality.md` was not reached, the check names it and the same command writes it. People who may push here are trusted, but slip.

**Corrected 2026-12-25:** after the second plan review the table of `docs/quality.md` belongs to `tools/views.py` alone, so one command and one row of `family.json` hold both files; the filters, the smallest picture and the edge of 4.5:1 are named.

**Build order:**

1. Draw the views with `tools/views.py`. Done when: `--out build/views` makes 17 views of each picture.
2. Pin numpy in `requirements.txt` and measure the ground under the labels and the surface. Done when: `manifest.json` holds the labels, `docs/quality.md` the table, and the tests are green on GitHub's clean runner.

- [x] Write `tools/views.py`: each picture whole, at Full HD, and filled, stretched, fitted, centred and tiled on 1024 x 768, 1920 x 1080 and 3840 x 2160, with the filters of Impossible OS: box for stretched and fitted, bilinear for Full HD and filled; `--out` draws them into a new folder under `build/`, whole or not at all. Done when: `tests/test_views.py` finds the parts and places of the old report (`docs/quality/wallpapers.md` at `2bd25c6`: filled takes 320 pixels from each side, fitted has 96 rows of black above, centred begins at 768 and 336, and at 3840 x 2160 stands at 640 and 360) and compares pixels of a drawn test picture in every way of laying it, with tiles that begin again at 2560 and 1440, once smaller, once as large and once larger than the screen; finds every pixel of noise where the two filters, written out in the test, put it, and not where the other one does; and the files of `--out`, opened again, have exactly the names, sizes and pixels of these views for the right design and light. A folder that exists, one outside `build/`, and a disk that refuses leave everything as it was and say so. Cheaper substitute: the browser as the judge.
- [x] Measure in `tools/views.py` the contrast (WCAG 2.2) of white `#FFFFFF` and of dark `#1B1B1B` labels without a shadow, in each of the 17 views. The ground is the whole cell of each of the first five icons at the left: 96 pixels wide and 84 high, the first at 8, 8, the next ones below it, all twice as large at 3840 x 2160. The worst pixel of a cell counts, so a label can be read wherever in its cell the letters stand; pixels beside the picture belong to the desktop and do not count, and neither does a cell that has none of the picture. The lowest value of all cells and views, cut to one decimal and never rounded up, is the contrast of the picture. Done when: the ten originals of today each have a colour with at least 4.5:1, and Silk by night has white; `tests/test_views.py` has a ground on which only white passes, one with only dark, one with neither and one whose views want opposite colours, the last two refused; known pairs of colours give the ratios of the standard; `#767676` passes with a written 4.5 (4.542) and `#777777` is refused with 4.4 (4.478); and with a manifest renewed for it, a bright patch of 5 pixels in the first cell, in the fifth, and at 3840 x 2160 is refused with its picture, view, cell, pixel and ratio, while the same patch beside the cells passes. Cheaper substitute: a look by eye.
- [x] Find 8-pixel blocks, seams and steps in soft gradients in `tools/views.py --surface`, for the originals or for the files that are named, with limits that `docs/quality.md` explains by the values of the ten originals and of spoilt ones. Done when: `tests/test_views.py` has a picture saved at quality 30, one cut to 32 levels, and one with a half made 4 levels darker, along and across, refused each by the name and the place of its fault with its value and limit, by `--surface` and, with a manifest renewed for it, by `--check`; all originals pass; and a JPEG that breaks off, one whose digest is not the one of the manifest (a decoder says nothing of a changed byte in the middle; a file that is named by hand has no digest), a PNG with the name of a JPEG, one of 8193 pixels on either side and a bad last picture are refused by name by `--check`, `--write`, `--surface` and `--out`, one of 8192 is read, one of 32 pixels on a side is measured, and one of 31 is refused by name as too small. Cheaper substitute: file size as the measure. **Corrected 2026-12-25:** the 32 pixels hold for a file that is named by hand; an original under 2560 x 1440 is refused by every command.
- [x] Write with `tools/views.py --write` into each design of `manifest.json` `labels`, with `light` and `dark`, each with `colour`, `#FFFFFF` or `#1B1B1B`, and `contrast`, a number with one decimal from 4.5 to 21; make the table of `docs/quality.md` from the same measures, and say in `docs/use.md` how a program reads it. `version` of the manifest stays, because nothing that was there changes. Done when: `tests/test_views.py` writes, reads back what it measured itself, finds every other key as before and a second run without a change; `python3 tools/views.py --check`, which is also the row `labels` of `family.json`, names a colour, a contrast or a table that is not the measured one, a design without `labels` and a value of a wrong kind, and `--write` puts them right in one go; the patch that `drift.yml` makes of a repair (the files `issue.py --repaired` names) passes that check on the files from before; and a refused picture, a full disk at either file and a run killed between the two leave whole files that the same command completes. Cheaper substitute: a table typed by hand.
- [x] Commit: `views: every design measured under a desktop`

**Test checkpoint:** `python3 tools/views.py --check` exits 0. With a bright patch in the first cell and the digest in the manifest renewed for it, it exits 1 and names the contrast, the view, the icon and the pixel; with the same patch outside every cell it passes. `python3 -m unittest tests.test_views` exits 0.

> **Verified:** 2026-12-25 | §3 | f4fa3d7296bf6e97c2efef8dd41d8e979068d6e9
> **Review:** `docs/reviews/d01-t01-s3.json`

## 4. Room for originals at 4K, and tools that compare and show

> **Started:** 2026-12-25T02:42Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T02:29Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s4-chain1.md`.

The designs of §6 to §8 are drawn at 3840 x 2160, while the first five stay at 2560 x 1440, so the manifest has to hold originals of two sizes. The tools learn to say whether a new original still is the picture it replaces, and to show the place of a fault. The first five at 4K are a matter of their own: they can only be enlarged, which `design/SPEC.md` forbids, so §14 asks the operator.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13 and Pillow. Pictures are read from this repository only, `--same` also from one of its commits; a damaged JPEG, one with a side over 8192 pixels and one that differs from its digest are refused by name, without a traceback. One run writes at a time; a killed run or a full disk leaves each old file whole and no half folder, and the next run completes what is missing. People who may push here are trusted, but slip.

**Build order:**

1. Give each original its own size in `manifest.json`. Done when: a 4K design stands beside one of 2560 x 1440, with all its cuts, in a test.
2. Write `--same` and `--faults`. Done when: a planted fault of each kind is named and cut out.
3. Correct what the documents say of enlarging. Done when: no sentence promises more than the files hold.

- [x] Write the size of each original into its row of `manifest.json` with `tools/cuts.py --write`; `master` stays 2560 x 1440 and is the least that every original has. `--write` is the one command that takes a changed original and records its digest; every other one refuses it. Done when: `tests/test_wallpapers.py` accepts one design at 3840 x 2160 beside one at 2560 x 1440, and refuses an original below that least, one of another shape, a pair whose two lights differ in size, a row without a size or with one of a wrong kind, and a row with a size that is not the one of its file. Cheaper substitute: one size for all, which would hold the new designs back.
- [x] Add the cut `2560` (2560 x 1440) to `manifest.json`, made as `web/<design>-<light or dark>-2560.jpg` for an original that is larger, because an original of that size is that file already. Done when: a test finds it for the 4K design only, and refuses one that is missing or too many; an original that grows to 4K and shrinks again, each time through a run that the disk breaks off, ends with exactly its files; and `tools/website.py`, `tools/release.py` and `tools/readme.py` build with both: the page offers each size with its true pixels and says "or larger" of the originals, as the README does, and the archive of a design holds it. Cheaper substitute: a 4K file for every screen.
- [x] Write `tools/views.py --same [COMMIT]`: each original, scaled to the size it had at that commit (`HEAD` when none is named), against the one it replaces, with a limit that a sketch on the first designs sets; it also prints how much detail stands above what the old size can hold. Done when: `tests/test_views.py` has it refuse a mirrored picture, one with a moved shape and another design, each with the value, the limit and the place, pass one that was only enlarged and say that it has no more detail, pass one with a fine pattern added and say at least 3 times as much, name a design that the commit does not have, name one that is gone since as a fault, and refuse a commit that is not there and a damaged picture in it. Cheaper substitute: two pictures side by side.
- [x] Let `tools/views.py --check`, `--surface` and `--same` cut out the place of each fault at its own size into a new folder under `build/` when `--faults` names one, with the name of the picture, the view, the fault and the pixel in the file's name; `--same` gives the new, the old and the difference. Done when: `tests/test_views.py` finds a planted patch, blocks, a seam and a step inside the cut that belongs to it, 256 pixels wide and high and with the pixels of the picture at the place that its name says, and a cut for each of several faults; a run without a fault makes no folder; a folder that exists or stands outside `build/`, and a disk that refuses, are refused and leave everything as it was; and the command still ends with 1 for the fault. Cheaper substitute: looking for the place in 170 views.
- [x] Say in `docs/sizes.md`, `docs/quality.md` and `README.md` which originals were enlarged before they came here: Vesper, Tideglass and Faultline from 1672 x 941. Done when: no sentence there or in `site/index.html` says that nothing was enlarged, and what is said of the cuts stays true. Cheaper substitute: a promise that the files do not keep.
- [x] Commit: `tools: originals of two sizes, compared and shown`

**Test checkpoint:** `python3 -m unittest tests.test_wallpapers tests.test_views tests.test_release` exits 0, `python3 tools/cuts.py` exits 0, and `python3 tools/views.py --same v1.0.0` exits 0 with ten originals.

> **Verified:** 2026-12-25 | §4 | a0cb650d243b78be96526c5e09f1ec212374d2ad
> **Review:** `docs/reviews/d01-t01-s4.json`

## 5. Room for tall pictures, made for phones

> **Started:** 2026-12-25T05:50Z

A phone shows a quarter of a wide picture. The designs of §6 to §8 bring a tall composition of their own, so the manifest, the checks, the website and the releases have to hold one, and a tool has to say whether the clock can be read on it. The first five have no source from which a tall picture could be drawn, a cut is what this plan refuses, and `design/SPEC.md` forbids to enlarge, so §15 asks the operator for theirs.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13 and Pillow. Pictures are read from this repository only; a damaged JPEG, one with a side over 8192 pixels and one that differs from its digest are refused by name, without a traceback. One run writes at a time; a killed run or a full disk leaves each old file whole, and the next run completes what is missing. People who may push here are trusted, but slip.

**Build order:**

1. Let a design say in `manifest.json` that it has tall pictures. Done when: a missing or changed one is a fault in a test.
2. Measure the place of the clock. Done when: a tall picture on which no clock can be read is refused in a test.
3. Show and offer them. Done when: the phone on the page shows the tall picture of a design that has one, in a test.

- [x] Let a design carry `"phone": true` in `manifest.json`: it then has `wallpapers/phone/<design>-light.jpg` and `-dark.jpg` at exactly 1440 x 3120, the size that `manifest.json` names once as `phone`, and `tools/cuts.py --write` gives each a row `phone` with path, digest, bytes and size. A design without the word has none and stays as it is. `--write` is the one command that takes a new or changed picture; every other one refuses it. Done when: `tests/test_wallpapers.py` accepts one design with and one without, and names as a fault a missing tall picture, a changed one, one of another size, a damaged one, one light alone, a row that says something else than its file, a row without the word, and a file in `wallpapers/phone/` that no design has; it refuses a word that is not `true` or `false` and a cut named `phone`; a run of `--write` that the disk breaks off leaves the old manifest and the next completes it; and a design that gives up its tall pictures loses the rows while every other file stays byte for byte. Cheaper substitute: a folder that no check reads.
- [x] Measure tall pictures in `tools/views.py --check`: the surface as for every original, and the clock. The picture is filled, its middle kept, on phones of 1170 x 2532, 1080 x 2400 and 1080 x 1920. The clock stands between 10 and 90 percent of the width and 8 and 28 percent of the height, whole pixels outwards, and one colour, `#FFFFFF` or `#1B1B1B`, has 3:1 at the worst pixel there on all three, the limit of WCAG 2.2 for large letters. `--faults` cuts out the worst place; `--surface`, `--out` and `--same` take tall pictures too, each checked against its digest like the wide ones. Done when: `tests/test_views.py` passes a quiet picture, refuses one with a feature that lies behind the clock on one of the three phones alone, for each of the three, passes the same feature just outside the box, refuses a ground on which both colours fail and one where each colour passes on another phone, and passes 3:1 while it refuses a shade less; the words name the picture, the phone, both contrasts and the pixel, and the cut shows that place; a planted seam is found; `--out` draws the three phones with their size and pixels; a tall picture that differs from its digest is refused by every command; `--same` passes an unchanged one, names a changed, a removed and a new one, refuses a damaged one in the commit, and passes a commit from before tall pictures; and the measures of the ten wide pictures stay the same. Cheaper substitute: a look without a measure.
- [x] Show and offer them on the website: the phone on the front page shows the tall picture of a design that has one, whole, also after another design was chosen, and the middle of the tablet picture, called so, for one that has none; under it stand the tall picture for the day and for the night as downloads with their pixels; the list of the design offers them as "Phones". The words of the page and the counts of `README.md` hold for both kinds. Done when: `tests/test_wallpapers.py` and `tests/test_release.py` build with one design that has them and one that has none, find in the ZIP of the website, in the one of the release and in the one of the design exactly the files that belong there, each with the digest of the manifest, `-phone` in the name of a tall one; `tools/browser/product.mjs` passes on a website with both kinds and on the one of today in three engines: it changes to a design with, to one without and back, finds the right file by day and by night, whole and in its size, the download equal to the file shown, and the old pictures kept when a tall one does not come, with a second try that works. Cheaper substitute: the tablet picture in a phone frame.
- [x] Say in `docs/sizes.md` and `docs/quality.md` what a tall picture is, which size it has, where the clock stands and how it is measured, and that no design has one before §6. Done when: every number there is the one in the code, by a test, and no sentence there, in `README.md`, in `design/SPEC.md` or in `site/index.html` says that every file is cut from the wide original. Cheaper substitute: a promise of phone pictures that are not there.
- [x] Commit: `tools: tall pictures for phones have a place`

**Test checkpoint:** `python3 -m unittest tests.test_wallpapers tests.test_views tests.test_release` exits 0, `python3 tools/cuts.py` exits 0 with the five designs unchanged, and `tools/common/browser/all.sh` exits 0 on a website with both kinds.

> **Verified:** 2026-12-25 | §5 | 06e3f77eadd54499c28bc54f7b9b6af729446eaa
> **Review:** `docs/reviews/d01-t01-s5.json`

## 6. Aurora, light over a dark horizon

> **Started:** 2026-12-25T13:13Z

A curtain of light over a low horizon: cold green and violet by night, a pale morning by day. The operator sees it on the page "Impossible Wallpapers progress" as soon as it is finished, and says so if it has to go.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and numpy in the versions of `requirements.txt`. The program draws from its own numbers and reads no file from outside; it writes into a new folder that is named, and never into `wallpapers/`. Pictures are read from this repository only; a damaged JPEG, one with a side over 8192 pixels and one that differs from its digest are refused by name. One run writes at a time and a killed run leaves the old files. Visitors use the website in Chromium, Firefox and WebKit.

**Build order:**

1. Draw the day and the night picture at 3840 x 2160 and at 1440 x 3120. Done when: four files stand in a new folder.
2. Put them into `wallpapers/`, name Aurora in `manifest.json`, then `python3 tools/cuts.py --write` and `python3 tools/views.py --write`. Done when: both checks, run again without `--write`, count Aurora and find no fault.
3. Make the README and the website again. Done when: both show Aurora.

- [x] Write the idea, the light and the quiet region of Aurora in `docs/designs.md` before the picture is in `wallpapers/`. Done when: one sentence tells it apart from every other design. Cheaper substitute: a picture that finds its name later.
- [x] Draw `wallpapers/aurora-light.jpg` and `wallpapers/aurora-dark.jpg` at 3840 x 2160 with one composition, and keep the program that draws them: `python3 tools/drawing.py aurora --out <new folder>`. Done when: the ribbon and the hills stand at the same place by day and by night, by a test that compares their edges; `python3 tools/views.py --check` finds no seam, block or step; a person sees none at full size; and a test draws all four at their own size and finds the grain of the program in each committed file, which an enlarged file, one moved by a pixel, a darkened day and another picture do not have. The command names a folder that exists, one inside `wallpapers/` and a full disk in a sentence, shows the new folder only when all four files are in it, and works at the next try. Cheaper substitute: the day picture made darker, or a file whose source nobody has.
- [x] Draw the phone pictures of Aurora as a composition of their own at 1440 x 3120. Done when: the turn of the ribbon that makes the design is whole in all three phones of `tools/views.py`, and its clock check passes by day and by night. Cheaper substitute: a narrow cut that loses the shape.
- [x] Add it to `manifest.json` with `"phone": true`, its colours and its focus, and make its sizes with `tools/cuts.py --write`. Done when: `python3 tools/cuts.py` exits 0; the laptop and the tablet cut keep the ribbon; the website offers the originals at 3840 x 2160, the cut at 2560 x 1440 and the tall ones; no other design changes a byte; `README.md` counts Aurora and shows it; and the browser check, on a website built for it, finds the phone of every design right, Aurora with its tall pictures. The tiles stand in full rows at 390 and 1280 pixels. Cheaper substitute: files without a row.
- [x] Look at it in all views of `tools/views.py --out`, and measure its labels. Done when: `docs/quality.md` holds the label and its contrast for both lights and says what the look found, and `docs/sizes.md` says which design has a 4K original and tall pictures. Cheaper substitute: the whole picture alone.
- [x] Show it on the existing private page "Impossible Wallpapers progress": first, large, by day and by night, with the commit that brought its files, which is pushed first, and every older entry kept. Done when: the page, read back, has both pictures and that commit, and is private. Cheaper substitute: a file that the operator has to find.
- [x] Commit: `wallpapers: Aurora, for the day and for the night`

**Test checkpoint:** `python3 tools/cuts.py` and `python3 tools/views.py --check` exit 0, `python3 -m unittest tests.test_wallpapers tests.test_drawing tests.test_release` exits 0 and fails when one of the new files is changed, and `python3 tools/website.py --out build/site`, into a folder that was not there, and `tools/common/browser/all.sh build/site` exit 0.

> **Verified:** 2026-12-25 | §6 | f55ce7de1020236ea189f1503c2b7d3a2bb3f6d9
> **Review:** `docs/reviews/d01-t01-s6.json`

## 7. Origami, folded planes of one sheet

> **Started:** 2026-12-25T16:31Z

One sheet of paper folded into large planes, warm white by day and graphite by night: the calmest design, for people who want no picture at all. The operator sees it on the page "Impossible Wallpapers progress" as soon as it is finished, and says so if it has to go.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and numpy in the versions of `requirements.txt`. The program draws from its own numbers and reads no file from outside; it writes into a new folder that is named, and never into `wallpapers/`. Pictures are read from this repository only; a damaged JPEG, one with a side over 8192 pixels and one that differs from its digest are refused by name. One run writes at a time and a killed run leaves the old files. Visitors use the website in Chromium, Firefox and WebKit.

**Build order:**

1. Draw the day and the night picture at 3840 x 2160 and at 1440 x 3120. Done when: four files stand in a new folder.
2. See `python3 tools/cuts.py` pass, so that no older picture is changed unseen. Copy the wide ones to `wallpapers/origami-light.jpg` and `-dark.jpg` and the tall ones, drawn as `origami-light-phone.jpg` and `origami-dark-phone.jpg`, to `wallpapers/phone/origami-light.jpg` and `-dark.jpg`, name Origami in `manifest.json`, then `python3 tools/cuts.py --write` and `python3 tools/views.py --write`. Done when: both checks, run again without `--write`, count Origami and find no fault, each copy is byte for byte the drawn file, and `git status` names no picture of another design. A run that breaks off leaves each file whole and `manifest.json` old; the next run finishes it.
3. Make the README and the website again. Done when: both show Origami.

- [x] Write the idea, the light and the quiet region of Origami in `docs/designs.md` before the picture is in `wallpapers/`. Done when: one sentence tells it apart from every other design. Cheaper substitute: a picture that finds its name later.
- [x] Draw `wallpapers/origami-light.jpg` and `wallpapers/origami-dark.jpg` at 3840 x 2160 with one composition, and keep the program that draws them: `python3 tools/drawing.py origami --out <new folder>`. Done when: the planes and the folds stand at the same place by day and by night, by a test that compares their edges and in which the night, moved by 12 pixels in any direction, fits worse; `python3 tools/views.py --check` finds no seam, block or step; a person sees none at full size; and a test draws all four at their own size and finds the grain of the program in each committed file, which an enlarged file, one moved by a pixel, a darkened day and another picture do not have. The command names a folder that exists, one inside `wallpapers/` and a full disk in a sentence, shows the new folder only when all four files are in it, and works at the next try. Cheaper substitute: the day picture made darker, or a file whose source nobody has.
- [x] Draw the phone pictures of Origami as a composition of their own at 1440 x 3120. Done when: the place where the folds meet, which makes the design, is whole in all three phones of `tools/views.py`, and its clock check passes by day and by night. A test finds the place where the folds meet inside each phone, the laptop and the tablet cut, with room around it, and fails for a cut that loses it. Cheaper substitute: a narrow cut that loses the shape.
- [x] Add it to `manifest.json` with `"phone": true`, its colours and its focus, and make its sizes with `tools/cuts.py --write`. Done when: `python3 tools/cuts.py` exits 0; the laptop and the tablet cut keep the place where the folds meet; the website offers the originals at 3840 x 2160, the cut at 2560 x 1440 and the tall ones; no other design changes a byte; `README.md` counts Origami and shows it; and the browser check, on a website built for it, finds the phone of every design right, Origami with its tall pictures. Seven tiles stand in two rows, four and three, at 390 and 1280 pixels, until Lumen (§8) fills the second. The browser check measures that at both widths: the tiles of each row, no tile and no name cut off, none outside the page. Cheaper substitute: files without a row.
- [x] Look at it in all views of `tools/views.py --out`, and measure its labels. Done when: `docs/quality.md` holds the label and its contrast for both lights and says what the look found, also under the icons and the open window of the website's desktop in both lights: the shapes do not compete with the labels, and `docs/sizes.md` says which design has a 4K original and tall pictures, and how to draw it again. Cheaper substitute: the whole picture alone.
- [x] Show it on the existing private page "Impossible Wallpapers progress": first, large, by day and by night, with the commit that brought its files, which is pushed first, and every older entry kept. Done when: the page, read back, has both pictures first and at the full width of the page, that commit, and every entry that it had before, by a list made before and after, and is private. Cheaper substitute: a file that the operator has to find.
- [x] Commit: `wallpapers: Origami, for the day and for the night`

**Test checkpoint:** `python3 tools/cuts.py` and `python3 tools/views.py --check` exit 0, `python3 -m unittest tests.test_wallpapers tests.test_drawing tests.test_release` exits 0 and fails when one of the new files is changed, and `python3 tools/website.py --out build/site`, into a folder that was not there, and `tools/common/browser/all.sh build/site` exit 0.

> **Verified:** 2026-12-25 | §7 | cb0fef558735fdbc507d40610d9e3ba355d2e263
> **Review:** `docs/reviews/d01-t01-s7.json`

## 8. Lumen, the impossible logo as light

> **Started:** 2026-12-25T21:58Z

The impossible shape of the family's logo, bent from one ribbon of light in an empty room, by the drawing rules of Impossible Brand: the design that says whose desktop it is. The operator sees it on the page "Impossible Wallpapers progress" as soon as it is finished, and says so if it has to go.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and numpy in the versions of `requirements.txt`. The program draws from its own numbers and reads no file from outside; it writes into a new folder that is named, and never into `wallpapers/`. Pictures are read from this repository only; a damaged JPEG, one with a side over 8192 pixels and one that differs from its digest are refused by name. One run writes at a time and a killed run leaves the old files. Visitors use the website in Chromium, Firefox and WebKit.

**Build order:**

1. Draw the day and the night picture at 3840 x 2160 and at 1440 x 3120. Done when: four files stand in a new folder.
2. See `python3 tools/cuts.py` pass, so that no older picture is changed unseen. Copy the wide ones to `wallpapers/lumen-light.jpg` and `-dark.jpg` and the tall ones, drawn as `lumen-light-phone.jpg` and `lumen-dark-phone.jpg`, to `wallpapers/phone/lumen-light.jpg` and `-dark.jpg`, name Lumen in `manifest.json`, then `python3 tools/cuts.py --write` and `python3 tools/views.py --write`. Done when: `python3 tools/cuts.py` and `python3 tools/views.py --check` count Lumen and find no fault, each copy is byte for byte the drawn file, and `git status` names no picture of another design. A run that breaks off leaves each file whole and `manifest.json` as it was before that command. Go on then with the copies and both commands with `--write`; the check before the first write is not repeated, and `git status` still has to name files of Lumen only.
3. Make the README and the website again. Done when: both show Lumen.

- [x] Write the idea, the light and the quiet region of Lumen in `docs/designs.md` before the picture is in `wallpapers/`. Done when: one sentence tells it apart from every other design. Cheaper substitute: a picture that finds its name later.
- [x] Draw `wallpapers/lumen-light.jpg` and `wallpapers/lumen-dark.jpg` at 3840 x 2160 with one composition, and keep the program that draws them: `python3 tools/drawing.py lumen --out <new folder>`. Done when: the logo and the floor stand at the same place by day and by night, by a test that compares their edges and in which the night, moved by 12 pixels in any direction, fits worse; `python3 tools/views.py --check` finds no seam, block or step; a person sees none at full size; and a test draws all four at their own size and finds the grain of the program in each committed file, which an enlarged file, one moved by a pixel, a darkened day and another picture do not have. The command names a folder that exists, one inside `wallpapers/` and a full disk in a sentence, shows the new folder only when all four files are in it, and works at the next try, by tests that run for every design. The logo is the one of Impossible Brand: `tests/logo.svg` is a copy of its `identity/logo.svg`, kept the same by a row in `family.json`; the program has the outlines of that file, and each of the four pictures fits the logo drawn from it better than one that crosses the other way or has a ribbon cut short. Cheaper substitute: the day picture made darker, or a file whose source nobody has.
- [x] Draw the phone pictures of Lumen as a composition of their own at 1440 x 3120. Done when: the logo is whole in all three phones of `tools/views.py`, and its clock check passes by day and by night. A test finds the logo inside each phone, the laptop and the tablet cut, with room around it, and fails for a cut that loses it. Cheaper substitute: a narrow cut that loses the shape.
- [x] Add it to `manifest.json` with `"phone": true`, its colours and its focus, and make its sizes with `tools/cuts.py --write`. Done when: `python3 tools/cuts.py` exits 0; the laptop and the tablet cut keep the whole logo; the website offers the originals at 3840 x 2160, the cut at 2560 x 1440 and the tall ones; no other design changes a byte; `README.md` counts Lumen and shows it; and the browser check, on a website built for it, finds the phone of every design right, Lumen with its tall pictures. The tiles stand in two full rows at 390 and 1280 pixels. The browser check measures that at both widths: the tiles of each row, no tile and no name cut off, none outside the page. Cheaper substitute: files without a row.
- [x] Look at it in all views of `tools/views.py --out`, and measure its labels. Done when: `docs/quality.md` holds the label and its contrast for both lights and says what the look found, also under the icons and the open window of the website's desktop in both lights: the shapes do not compete with the labels, the ribbons can be told apart at each crossing, the floor gives the light back, and the night is comfortable on the smallest phone too, and `docs/sizes.md` says which design has a 4K original and tall pictures, and how to draw it again. Cheaper substitute: the whole picture alone.
- [x] Show it on the existing private page "Impossible Wallpapers progress": first, large, by day and by night, with the commit that brought its files, which is pushed first, and every older entry kept. Done when: the page, read back, has both pictures first and at the full width of the page, that commit, and every entry that it had before, by a list made before and after, and is private. Cheaper substitute: a file that the operator has to find.
- [x] Commit: `wallpapers: Lumen, for the day and for the night`

**Test checkpoint:** `python3 tools/cuts.py` and `python3 tools/views.py --check` exit 0, `python3 -m unittest tests.test_wallpapers tests.test_drawing tests.test_release` exits 0 and fails when one of the new files is changed, and `python3 tools/website.py --out build/site`, into a folder that was not there, and `tools/common/browser/all.sh build/site` exit 0.

> **Verified:** 2026-12-26 | §8 | a0ef6ce8e9ba62c774e93a7d49761a771f91983d
> **Review:** `docs/reviews/d01-t01-s8.json`

## 9. Pictures that follow the day

> **Started:** 2026-12-26T16:49Z

**Corrected 2026-12-26:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-26T03:32Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s9-chain2.md`. All is built and answered there; its round was run without the design lens that a section with a surface needs, so the chain is run again. The completion review of that chain made two things stricter: the program for Windows is whole or not there, and a Mac is used through its Settings.

**Corrected 2026-12-26:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-26T02:00Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s9-chain1.md`. The second plan review made the items below stricter: every design on every desktop, a real Windows 11 and an account without administrator rights, files with a name of their own, and no way over a background that could not come back. A signature is for the bytes and not for the name: an archive of 1.1.0 that is the same file in 1.2.1 is accepted with it.

A pair is made to change with the time of day, and only GNOME does it by itself. Each system gets the pair in the form it takes.

**Phase:** 3
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** find the file for one's own system beside the design, and know that it changes by itself.
**Treatment:** one more row in the card of a design, in the form of the rows for the sizes
**Chrome:** family header, desktop with the day and night line, design tiles, screens, downloads
**Threat model:** Windows 11 24H2 or newer with its own PowerShell 5.1, macOS 15 or newer, GNOME 46 or newer; no administrator rights, one user, one run at a time. An archive may be unpacked in part, a picture may be missing, the disk may fill, a file may be held by another program, and a run may be killed at any point: then a sentence says what is wrong, nothing that was there before is lost, and the next run, or the one that takes all away, ends well. The wallpaper the user has now is remembered and can come back; one the user chooses later is never replaced. The maker runs on Linux with Python 3.13 or newer. What GitHub answers is input from outside. People who may push here are trusted, but slip.

**Build order:**

1. Make the files with `tools/packs.py`, one of each kind for each design. Done when: each ZIP holds the two originals of its own design byte for byte, and the `.heic` both of them at their own size within 1.5 levels on average, the right one for each light.
2. Put them into `tools/release.py`, `SHA256SUMS`, `release.json` and `tests/open_release.py`. Done when: a file that is missing, too many, of another design, of a smaller size or with its lights changed over is refused by name.
3. Prove them on the systems in `.github/workflows/systems.yml`, which takes the files of the release that `release.yml` built, and nothing is published before it is green. Done when: Windows, macOS and GNOME each show the light and the dark picture.
4. Put them on the website and write `docs/use.md`. Done when: each step was followed once as written, on the way in, to another design and back.
5. See that `family.json` and `CHANGELOG.md` say the next version, 1.2.1 at last, and tell what is new, publish it, and read it back, also from the website that follows it. Done when: the links of the website give the published files.

- [x] Make a ZIP for GNOME in `tools/packs.py` with both pictures and `install/gnome.sh`, which copies them, writes the background file with their place, sets both, and with `--remove` takes everything away. Done when: in a container with GNOME 46 and in one with the newest, the Settings list the design by its name, the desktop shows the dark picture in the dark style and the light one in the light, for each design, `--remove` brings back both backgrounds from before, also after two designs and after a run that was killed at any line, each setting chosen later stays by itself, a missing, empty or half picture is refused before anything changes, a full disk leaves the background and its pictures whole and says so, files of somebody else stay, and no file of ours is left. Cheaper substitute: two commands to type.
- [x] Make a `.heic` for macOS with the `apr` appearance tag in `tools/packs.py`. Done when: the metadata read back names the light and the dark picture, each decoded picture differs from its original by 1.5 levels at most on average, and on macOS 15 and on the newest macOS, with the file added in System Settings as `docs/use.md` says, the desktop shows the dark picture of each design in the dark appearance and the light one again after it, and the picture from before when that is chosen again. Cheaper substitute: two files to change by hand.
- [x] Make a ZIP for Windows with both pictures, a `.themepack` for each light, and `install/windows.ps1`, which changes them when Windows says that the app colour changed, starts at sign-in, and with `-Remove` takes everything away; `Use.cmd` and `Remove.cmd` do it with a double click, and Settings, Apps lists it. Done when: on GitHub's Windows 11 and Windows Server 2025 each `.themepack` of each design sets its picture and its colour and a saved theme brings both back, the program changes the desktop both ways for each design, is started by Explorer from the list of the sign-in, ends when another wallpaper is chosen though the colour stays, and gives back the wallpaper from before when Settings, Apps takes it away; and `tests/windows.ps1`, on a registry branch of its own and as a person without administrator rights, finds that every value comes back with its kind or its absence, also after two designs and after runs killed at each step, that a colour changed while nothing ran is caught up at the start, that a second program ends at once, that a wallpaper chosen in between stays and ends the program, that a slide show, Spotlight, also the one of a new Windows 11, and a picture for each screen are refused with a reason, that a missing, empty or half picture is refused before anything changes, that a file that cannot be written or is held leaves the design from before whole and the next run ends well, that files of somebody else stay, and that no program, file or key is left. Cheaper substitute: a task that runs every minute.
- [x] Put the packs into the release, into `release.json` and on each design's row of the website, each with its system and its size, as links that need no JavaScript. Done when: the website names only files that a public release has and shows no row for a release without them, the browser check, with scripts switched off, finds each link with its design and system in its name, by keyboard, in both lights at 390 and 1280, and loads the file of each by keyboard and by touch, the help leads to its steps, each download is read back after publishing and is byte for byte the file that was tried on its system, and on Windows, macOS and GNOME one selection sets both lights, which then follow the appearance of the system without a second file to choose. Cheaper substitute: files that only the repository has.
- [x] Sign where the files come from: `.github/workflows/release.yml` has GitHub attest each file of the release, without a key of our own, and `docs/use.md` says how to verify it. Done when: `gh attestation verify`, asked for this repository and its `release.yml`, accepts every file of 1.2.1 from the public address and refuses one with a changed byte, one of 1.1.0 with bytes of its own, which has none, and a right one when another workflow is asked for. Cheaper substitute: checksums that lie beside the files.
- [x] Commit: `packs: pictures that follow the day on every system`

**Test checkpoint:** `python3 -m unittest tests.test_packs` exits 0 and fails when a pack names a picture that is not in it; `systems.yml` is green on Windows, macOS and GNOME, and red when a pack has its two lights changed over.

> **Verified:** 2026-12-27 | §9 | 4cea33670140274652b4a272b76180dae429945e
> **Review:** `docs/reviews/d01-t01-s9.json`

## 10. Page of its own for every design

> **Started:** 2026-12-27T04:03Z

**Corrected 2026-12-27:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-27T03:23Z; its review chain is kept as `docs/reviews/01-wallpapers/D01-T01-s10-chain1.md`. The first plan review found the threat model too narrow and other items too loose; all are stricter now, and a threat model that changes needs a new review. What the plan asks for is built already, in the three commits before this one, and nothing of it is public.

**Corrected 2026-12-27:** the choice of the file belongs to the page of a design and is made in `site/design.js`, not in `site/walls.js`; what both kinds of page share is `site/desk.js`. The first page gets shorter by what its cards lead to now. The new files for GNOME reach people with a release, 1.3.0.

A design needs an address that can be shared and found, with its own title, picture and downloads.

**Phase:** 3
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** see one design whole, understand it, and take it for the device at hand.
**Treatment:** the picture first, controls quiet below it, light and dark ground
**Chrome:** family header, desktop with the day and night line, design tiles, screens, downloads
**Threat model:** The maker runs on Linux (WSL and GitHub's runner) with Python 3.13 or newer; one run writes at a time and a killed run leaves the old files whole. Visitors come with today's Chromium, Firefox and Safari, on a phone, a tablet or a wide screen, with keyboard, mouse or touch, and with or without scripts; the part of an address after `#`, the size of a screen and a picture that does not load are input from outside. On GNOME 46 or newer a person without administrator rights starts the two files from Files: an archive may be unpacked in part, a disk may fill, a run may be killed or broken off, and a background may be chosen meanwhile; all that holds for `install/gnome.sh` holds here. Files of other repositories and answers of GitHub are checked before use. What Windows and Mac get stays as it is. People who may push here are trusted, but slip.

**Build order:**

1. Draw the page in `design/SPEC.md`. Done when: both widths and lights are there, and the built page was looked at beside it at 390, 768, 1024 and 1280, in both lights.
2. Build it in `tools/website.py`. Done when: the browser check passes.
3. Publish 1.3.0 with the new files for GNOME, and read it back. Done when: the website that follows it gives the published files.

- [x] Build `/<design>/` in `tools/website.py` with the desktop, the story, the colours, the phone picture and every download. Done when: each design of `manifest.json` has its page with its own title, description, shared picture, story, colours and both pictures, and every file of its row there, stands in the sitemap and works without scripts, and `tests/test_site.py` fails when one of these is missing or of another design. A design without files for the systems keeps its pictures. The line, the icons, the full screen, also where it is refused, and Escape work as on the first page, and the focus comes back. A picture that does not load is said, with a button that tries again, and the files stay. Cheaper substitute: an anchor on the first page.
- [x] Offer the day and the night of a design in one archive, made by `tools/website.py`, beside its single files. Done when: one press on the page of the design brings its two wide originals byte for byte, the licence and nothing else, by the browser check, and `tests/test_site.py` finds the same for each design. Cheaper substitute: the archive of all designs.
- [x] Offer first the file that fits the visitor's screen in `site/design.js`. It is one that covers the pixels of the screen, of the nearest shape, and of those the smallest; where none covers it, the one that is enlarged least, and a sentence says that the screen is larger. A screen that stands upright gets the tall picture before that rule, where a design has one. A screen that is not known gets the original. The size in pixels and in MB stands there, and all follows when the screen is turned or another one. Done when: at 1920 x 1080, 2560 x 1440, 3840 x 2160, on a laptop with a dense screen, on a tablet, lying and upright, and on a phone the browser check gets the right file in both lights, for a design with and one without a tall picture, each file that comes has the checksum of the manifest, and all others stay reachable. Cheaper substitute: the largest file for all.
- [x] Let the keys left and right go to the neighbouring design. Two links do the same for touch and mouse. Done when: the browser check goes round once and Back returns step by step, and the keys stay with the line, the dialog and whatever else needs them. Cheaper substitute: the mouse alone.
- [x] Let the first page show a card for each design that leads to its page. Done when: the browser check finds each card with the name of its design, its line and both lights, and opens it by keyboard and by touch, at 390 and 1280 in both lights, also without scripts, and every file that stood on the first page stands on a page of a design. Cheaper substitute: the same downloads in two places.
- [x] Lead the old addresses `/#<design>` and `/#try-<design>` on. The first went to the downloads and the second to the desktop, and so they do now. Done when: the browser check lands at the right place from both, for each design, also when the part after `#` changes in an open page, and Back from each of them leads to the page before. A name that is no design stays on the first page. Cheaper substitute: dead addresses.
- [x] Draw a clock on the phone of the page of a design with tall pictures, on a press of one button that takes it away again, in the place that `tools/views.py` measures in the colour that it measures there, `#FFFFFF` or `#1B1B1B`, and on each of its three phones. Done when: the browser check finds the clock inside that place and in the measured colour on all three, by day and by night. Cheaper substitute: a sentence that says where the clock stands.
- [x] Let a person on GNOME use a pack and take it away without typing: two files of the ZIP that `Files` runs with "Run as a Program". Done when: `tests/gnome.sh` starts both from `Files` on GNOME 46 and on the newest, the design is there and both backgrounds from before come back, without a change of rights by hand, a window says what happened, read from that window by the test, also when the installer is missing, empty or cut off, and closes with Enter, and `docs/use.md` says where to press. Cheaper substitute: the two commands of today.
- [x] Publish 1.3.0 from the commit that was tested, tell in `CHANGELOG.md` what is new, and see that the README and the documents lead to the new pages. Until it is public the pages offer 1.2.3, for which the typed commands in `docs/use.md` hold. Done when: `systems.yml` was green on the files before they were published, each public file is byte for byte one of those, `gh attestation verify` accepts it, and each file for a system loads in full from the live page of its design in Chromium, Firefox and WebKit, compared by design, system and checksum. Cheaper substitute: files on `main` that nobody can load.
- [x] Commit: `site: every design has its page`

**Test checkpoint:** `node tools/common/browser/check.mjs build/site --all` exits 0 and fails when a design loses its page.

> **Verified:** 2026-12-27 | §10 | e62088550d4209b201dce85026be1e1c436e3048
> **Review:** `docs/reviews/d01-t01-s10.json`

## 11. Answers of Impossible OS and Brand, and the traces of a red run

What this repository can prove by itself about its importers is D01 T01 §18. Here stands what only others can decide: whether the old copy in Impossible Brand goes, how the website hands Impossible OS a design with one press, and how many traces the shared browser check keeps. It waits for Impossible OS, Impossible Brand and Impossible Icons.

**Phase:** 3
**Needs:** third-party
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Write each answer into `tools/importers.py`, which makes `docs/who-uses-them.md`. Done when: it names what Impossible OS and Impossible Brand said.
2. Offer the press that Impossible OS names. Done when: the browser check finds it.

- [ ] Wait until the copy of Impossible Brand is gone (asked on 2026-12-27, 1798378737778607-768cf0; its answer 1798379862103935-ca8ab7: its tools still use the folder, and its D04 T02 §10 removes it after Impossible OS has switched, and tells us) and see whether its old copy is gone. Done when: the wallpapers are in one place only and `docs/who-uses-them.md` says so. Cheaper substitute: two places that may differ.
- [ ] Take the answer of Impossible OS (asked on 2026-12-27, 1798378737683973-ab410e) how the website hands it a wallpaper with one press, both lights at once, so that the system changes them with its appearance and nobody replaces a file by hand, and offer that press beside the downloads. Done when: the browser check finds the button with the address that Impossible OS names, for both lights where the system can take them and else for the light that is shown, and nothing where the system has no such way; if Impossible OS refuses, its answer stands in `docs/who-uses-them.md`. Cheaper substitute: the way by hand in `docs/use.md` alone.
- [ ] Prove the copy of Impossible OS in `tools/importers.py`, once its D08 T01 §12 has brought `wallpapers` to `resources/backgrounds` and the list of Impossible SDK has a row for it. Done when: `docs/who-uses-them.md` names it with its commit. Cheaper substitute: leaving it out.
- [x] Keep in `.github/workflows/pages.yml` a trace of every broken page of a red run, also after the fifth of one browser, once `tools/common/browser/check.mjs` of Impossible Icons lets the number be named (asked for on 2026-12-27). Done when: seven planted faults in one browser leave seven traces in the artifact of the run, each with its own step, and pages that were looked at in one window are together in its trace. Cheaper substitute: the five that are kept now.
- [ ] Say on `docs/who-uses-them/` of the website when a look last compared every copy, in `tools/website.py`. Done when: the page has the day and the hour of the last look that got every answer, and says so when that is more than a day ago, while `docs/who-uses-them.md` stays the same file from look to look. Cheaper substitute: the link to the looks of the robot that stands there now.
- [ ] Commit: `family: the answers of the importers`

**Test checkpoint:** `python3 tools/drift.py` exits 0 and names Impossible OS, and the check of the browsers finds the press or `docs/who-uses-them.md` says why there is none.

## 12. Picture for shared links on GitHub

GitHub has no way for a program to set the picture that is shown when somebody shares the repository. The operator uploads it once.

**Phase:** 99
**Needs:** operator
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Open Settings, General, Social preview of the repository on GitHub and upload `identity/social-preview.png`. Done when: a shared link shows it.

- [ ] Upload `identity/social-preview.png` under Settings, General, Social preview. Done when: `https://github.com/rizonesoft/ImpossibleWallpapers` shows it as `og:image`.
- [ ] Commit: `notes: picture for shared links set`

**Test checkpoint:** `curl -s https://github.com/rizonesoft/ImpossibleWallpapers | grep -c 'repository-images'` prints 1 or more.

## 13. Repairs of the shared tools, adopted

> **Started:** 2026-12-27T11:08Z

The outside review (§1) found faults in `tools/common/`, which Impossible Icons owns. They were asked for on 2026-12-24 in four requests, a fifth asks for a trace of what fails in a browser, and the review of §2 added a sixth; `docs/reviews/01-wallpapers/first-version.md` lists them.

**Corrected 2026-12-27:** the section waited for the owner and does so no longer. Impossible Icons answered the first five with its commit 2f8b515 and the sixth before that, and this repository has its kit as of b1c7570 (5e52a68 before that), with the tests that prove each answer. `tests/test_site.py` runs those of Python in every suite, and `.github/workflows/pages.yml` runs `tools/common/browser/check.test.mjs` in three browsers before the website is published. Each item now names its test, and the items look at the list and the website of this repository as well, not only at the examples of the kit.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Take the kit with `python3 tools/drift.py --repair`. Done when: `site kit` reads `in step`.
2. Show that each fault is gone here. Done when: the record names the commit and the test for each request.

- [x] Adopt the answer to `1798143274864256-ea7fc1`, writes that break off. Done when: a test in `tests/test_site.py` ends `tools/drift.py --repair` of a copy of this repository after its first replaced file; each file is then whole, old or new, a file of a person beside them stays, and the next repair makes all of them right and passes over the part of a file that the ended one left, because its name does not prove whose it is. A refused rename leaves the old website, `README.md` and `family.json` as they were. Cheaper substitute: the word of the owner.
- [x] Adopt the answer to `1798143274925900-6cae63`, wrong answers from outside. Done when: a test in `tests/test_site.py` gives every row of `family.json` that asks somebody else what is wrong for it, and each says so while the rows after it are looked at and no file changes. For the copies, the family list and the entry on GitHub, HTML, a list and an empty object read `unreachable`; the release reads `unreachable` for HTML and `changed` for a list without the known release; a link is right with any text and `unreachable` without one; the website reads `changed` when one byte differs. Cheaper substitute: a caught exception around the whole run.
- [x] Adopt the answer to `1798143274963978-173098`, checks that pass without checking. Done when: `python3 tools/drift.py --live-only` without `--built` ends with 2 and a sentence, and `tools/website.py` ends with a fault that names the page and the address when `site/index.html` asks for a script that is not there, both in `tests/test_site.py`. Cheaper substitute: reading the code.
- [x] Adopt the answer to `1798143275025030-bb5a54`, the browser check and the menu. Done when: `tests/browser.test.mjs` takes a picture below the fold away from the built website and `tools/common/browser/check.mjs` names it with its page in each browser, never with more than two pages at a time; and `tools/browser/product.mjs` presses Escape on a control inside the menu of a phone, finds it closed with the focus on its button, opens it again, and finds the focus elsewhere untouched when the menu was closed already. Cheaper substitute: a second copy of the check.
- [x] Adopt the answer to `1798145094070929-90e63d`, a trace of what fails. Done when: `tests/browser.test.mjs` plants two faults in two windows on the built website; both are named with page, width and light, each keeps a trace of its own that holds its step, and a website without a fault leaves none (corrected 2026-12-27: it was one trace for each browser until Impossible Icons gave each fault its own in 83780dd). Cheaper substitute: the line of text alone.
- [x] Adopt the answer to `1798151217365504-ab18f5`, the token that travels with a redirect (`docs/phase-runs/2026-12-25-phase-1.md` has the request). Done when: `test_only_github_gets_the_token` in `tools/common/test_common.py` finds no `Authorization` on a request that is sent on to another host. Cheaper substitute: a list of trusted hosts beside it.
- [x] Keep in `.github/workflows/drift.yml` what a look has fetched, for the next one. Done when: on GitHub a repair is ended in the middle of its files, a second runner goes on with those that were kept and says how many, a file that was damaged in between is fetched again, a finished repair keeps nothing, and a run whose look never began leaves the older files. Cheaper substitute: every file fetched again after a run that broke off.
- [x] Write into `docs/reviews/01-wallpapers/D01-T01-s13.md` a table of each fault of the six requests with the test that finds it and the commit of the kit. Done when: every number of the requests has a row, and what no test finds is asked of the owner. Cheaper substitute: one test for each request.
- [x] Commit: `family: the repaired shared tools`

**Test checkpoint:** `bosun run -- python3 -m unittest discover -s tests` exits 0, `ENGINES=chromium,firefox,webkit node --test tests/browser.test.mjs` on the built website exits 0, and `python3 tools/drift.py` names `site kit` as `in step` in a run that repairs nothing. Each new test fails when the refusal that it is for is taken out of the kit.

> **Verified:** 2026-12-27 | §13 | 17c3a90abd2a012ae46fa6cdf8e5843a55675cf6
> **Review:** `docs/reviews/d01-t01-s13.json`

## 14. Originals at 4K for the first five designs

A 4K monitor enlarges the first five originals by half. No larger master exists: Vesper, Tideglass and Faultline came as 1672 x 941 (Impossible Brand, `bcc9eb8`) and were enlarged to 2560 x 1440 there, Silk and Strata are known at 2560 x 1440 only, and nothing that could draw them again was kept. `design/SPEC.md` says "Nothing is enlarged".

**Question for the operator:** may the first five be enlarged with a model for super resolution, whose finest detail is made up? If yes, `design/SPEC.md` gets that exception and the documents say how they were made. If no, they stay at 2560 x 1440, or five new designs drawn at 4K take their place, and this section is withdrawn.

**What a sketch showed (2026-12-25):** Real-ESRGAN (BSD-3-Clause) and SwinIR (Apache-2.0) alone shift colours and draw dark lines beside bright edges. With the tone and colour of today's file, only the structure below 3 pixels from the model, and each pixel held between the values around it, neither was seen on six places. Nothing of it is in this repository.

**Phase:** 2
**Needs:** owner-decision
**Surface:** no
**Threat model:** Linux with Python 3.13 and Pillow. The model runs once, outside this repository; its result is checked like any picture, and no weight or library of it is kept here. One run writes at a time; a killed run leaves each old file whole, and the next completes what is missing. People who may push here are trusted, but slip.

**Build order:**

1. Write the answer of the operator into `design/SPEC.md`. Done when: the rule and the plan agree.
2. Make the ten pictures at 3840 x 2160 and renew the cuts. Done when: all sizes come from the new originals.

- [ ] Write the exception into `design/SPEC.md`, and how the pictures were made into `docs/designs.md`: the sizes they came in, the models with their licence and digest, the recipe, and that the finest detail is made up. Done when: no sentence there or on the website says otherwise. Cheaper substitute: a claim of new drawings.
- [ ] Let `tools/views.py --same` take one design by its name, and give a fourth cut with `--faults` in which small differences are made strong. Done when: a test names one design and only its two originals are read, and a difference of 2 levels is 100 at least in the new cut while the exact one stays. Cheaper substitute: all ten pictures for each try.
- [ ] Make Silk, Vesper, Tideglass, Faultline and Strata at 3840 x 2160 in both lights in `wallpapers/`. Done when: `tools/views.py --same v1.0.0` passes and prints more detail than an enlarged file for each, `tools/views.py --check` passes, and each was looked at in full size beside today's. Cheaper substitute: a plainly enlarged file.
- [ ] Tell each importer with `helio ask`, after the push, that sharper files are ready. Done when: each has a request with the commit and the digests, and its number stands in the run file; their commits belong to D01 T01 §11. Cheaper substitute: waiting until they notice.
- [ ] Commit: `wallpapers: the first five at 4K`

**Test checkpoint:** `python3 tools/cuts.py` and `python3 tools/views.py --same v1.0.0` exit 0 with ten originals of 3840 x 2160.

## 15. Phone pictures for the first five designs

A phone shows a quarter of a wide picture, and the first five have no tall one. The smoke of Vesper, the glass of Tideglass and the stone of Faultline came as finished pictures; nothing that could draw a tall composition was kept, a cut loses the shape, and `design/SPEC.md` forbids to enlarge.

**Question for the operator:** where do the tall pictures of the first five come from? Either new ones are made with a picture generator that the operator names and pays, in the style of today's, or these five keep the middle of the wide picture on phones and this section is withdrawn.

**Phase:** 2
**Needs:** owner-decision
**Surface:** no
**Threat model:** Linux with Python 3.13 and Pillow. Pictures are read from this repository only; a damaged or oversized JPEG is refused before it is decoded whole. One run writes at a time and a killed run leaves the old files.

**Build order:**

1. Write the answer of the operator into `docs/designs.md`. Done when: it says how the pictures were made.
2. Make ten pictures at 1440 x 3120. Done when: the main shape is whole in each.

- [ ] Make the phone pictures of Silk, Vesper and Tideglass in `wallpapers/phone/`. Done when: `tools/views.py --check` passes with them and each was looked at in full size beside the wide one. Cheaper substitute: a cut of the wide picture.
- [ ] Make the phone pictures of Faultline and Strata. Done when: the same holds. Cheaper substitute: a cut of the wide picture.
- [ ] Commit: `wallpapers: tall pictures of the first five for phones`

**Test checkpoint:** `python3 tools/cuts.py` and `python3 tools/views.py --check` exit 0 with five designs that have tall pictures.

## 16. Windows by the sun, without another program

Windows 11 has a light and a dark appearance and no switch between them by the hour. The pictures follow that appearance, so a person who wants them to change with the day needs a second program, and `docs/use.md` names Auto Dark Mode. Both lights would then change with nothing else to install. The review of D01 T01 §9 brought this up as its gap 4.

**Question for the operator:** may the program for Windows also switch the appearance of all of Windows between light and dark at two times of the day, when a person asks for it? It would change a setting of the whole system, and not only the wallpaper. If no, `docs/use.md` stays as it is and this section is withdrawn.

**Phase:** 3
**Needs:** owner-decision
**Surface:** no
**Threat model:** Windows 11 24H2 or newer with its own PowerShell 5.1; no administrator rights, one user. The computer may sleep or be off at the time of a change, and the clock may be changed; then the right light comes with the next look. A light that the person chooses stays until the next time of change. A run may be killed at any point, and the way back takes everything away.

**Build order:**

1. Write the answer of the operator into `docs/use.md`. Done when: it says what is switched and how to stop it.
2. Build it in `install/windows.ps1`. Done when: `tests/windows.ps1` passes with it.

- [ ] Let `install/windows.ps1` take two times of the day, and switch the appearance of Windows at each. Done when: `tests/windows.ps1` moves the clock over both and over a time asleep, and the light is right each time. Cheaper substitute: the other program that `docs/use.md` names.
- [ ] Take it away with `Remove.cmd` as well. Done when: the test finds the appearance from before and nothing of ours. Cheaper substitute: a switch that stays.
- [ ] Commit: `packs: Windows changes with the hour by itself`

**Test checkpoint:** `tests/windows.ps1` on GitHub's Windows 11 ends with 0 faults, and fails when one of the two times is left out.

## 17. GNOME: a design in Appearance with one press

A person on GNOME loads a ZIP, unpacks it, opens the folder and runs `Use.sh` with a right click, and a terminal window says what happened. The Appearance page of GNOME needs one press for a background that is there already. A package that brings all designs would put them into that page, with no terminal at all. The review of D01 T01 §10 brought this up as its gaps 5 and 6.

**Question for the operator:** may the wallpapers also be published as a package for GNOME, such as a Flatpak or a `.deb`? It is one more thing to publish, to sign and to keep up with each new GNOME, and a shop for programs wants an account in the name of the operator. If no, the ZIP stays the way and this section is withdrawn.

**Phase:** 3
**Needs:** owner-decision
**Surface:** no
**Threat model:** GNOME 46 or newer on a system with its own shop or installer; the person may have administrator rights or not. The package is signed by whoever publishes it, and it holds only pictures and the lists that name them. A removal while a design is in use leaves the background of the system, and a run may be broken off at any point.

**Build order:**

1. Write the answer of the operator, and the kind of package, into `docs/use.md`. Done when: it says how it is installed and removed.
2. Build it in `tools/packs.py`. Done when: `tests/gnome.sh` installs it.

- [ ] Make one package with every design for GNOME in `tools/packs.py`. Done when: after its installation the Appearance page lists each design by name, one press sets it for the day and for the night, and no terminal window opens. Cheaper substitute: the ZIP of each design.
- [ ] Say in the graphical installer of the system what happened. Done when: a success is seen in Appearance and asks for no key and no window to be closed, and a failure, with a full disk and with a broken package, is said in a graphical window with what the person can do next, both read by `tests/gnome.sh`. Cheaper substitute: the terminal window of `Use.sh`.
- [ ] Take it away as every other program. Done when: `tests/gnome.sh` finds no file of ours and a background that can be drawn. Cheaper substitute: a list of files to delete.
- [ ] Commit: `packs: GNOME gets all designs in one package`

**Test checkpoint:** `tests/gnome.sh` ends with 0 faults on GNOME 46 and on the newest, and fails when a design is missing from the package.

## 18. Who uses the wallpapers, each copy compared

Impossible Fonts, Brand, Icons, Cursors and Sounds take files from here. Impossible SDK keeps the list (`site/family.json`). Nobody compares those copies with the commit they came from, and a visitor cannot see who uses them. This was part of D01 T01 §11 and waits for nobody, so it stands alone since 2026-12-27.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. Files of other repositories and answers of GitHub are input from outside: they are checked before use, an answer that is missing or broken changes no file, and nothing from them is run or reaches the page unchecked. One run writes at a time; a run killed at any point leaves the old page whole. People who may push here are trusted, but slip.

**Build order:**

1. Read the rows about this repository in `tools/importers.py`. Done when: each row has an answer.
2. Compare each copy with the commits here. Done when: a changed copy is a fault.
3. Write `docs/who-uses-them.md`. Done when: the website shows it as a guide.
4. Let `tools/drift.py` renew it. Done when: `family.json` has the row.

- [x] Read in `tools/importers.py` every row of `site/family.json` of Impossible SDK whose owner is this repository and whose consumer is another one. Done when: each row has one result of its own, and tests find a row that names a file which is not here, a row twice, two rows for one place, a kind or a key that is not known, a path with `..`, a consumer that is not among the `links` of `family.json`, and one light of a design without the other, each named with the importer. No row at all counts as no answer. Cheaper substitute: a list kept twice by hand.
- [x] Ask GitHub in `tools/importers.py` for the public commits of `main` that changed a path, so that no `.git` is needed: `made()` in `tools/common/drift.py` makes a file in a copy without one. Done when: a test runs the real repair in such a copy, and one with more than 100 commits reads every page of the answer. Cheaper substitute: `git log`, which is empty there.
- [x] Find for each copy, a file or a folder, the newest of those commits with the same files, in `tools/importers.py`. Done when: tests with a copy that is the newest, one that is two changes behind, one with a changed file, one with a file less, one with a file more and one with a link in the place of a file give each its own answer, the last four are faults that name the file, and a commit here that changes only other files, the page itself among them, changes no answer. Cheaper substitute: comparing with the newest commit only.
- [x] Prove a pin (Impossible Fonts) in `tools/importers.py`. Done when: the older commit it names passes, and tests find another repository beside it, a commit that is not in `main` here, a short commit, no digests, one light without the other, a digest that is wrong and a file that is not in that commit. Cheaper substitute: trusting the commit it names.
- [x] Refuse in `tools/importers.py` to guess when nobody answers. Done when: tests with silence, HTML, `[]`, `{}`, a cut answer and a list of files that says `truncated` in the place of each question end with exit code 75, and `docs/who-uses-them.md` keeps its bytes. A whole list without the file is a fault and ends with 1. Each repository is read at one commit, whatever is pushed meanwhile. Cheaper substitute: a page without the importer that was silent.
- [x] Write `docs/who-uses-them.md` with `python3 tools/importers.py --write`. Done when: each row stands there with the importer, what it uses, the commit it has as a link, its date, and how many changes of just these files it is behind, with a link to those changes. It says what is counted, a second run changes no byte, and a test compares each address and number with the answers it was made from. Cheaper substitute: a list written once.
- [x] Let nothing from outside reach the page of `tools/importers.py` unchecked. Done when: a test with Markdown, HTML and `javascript:` in each value of a row and of an answer finds none of it in the HTML that `tools/website.py` makes of the page. Cheaper substitute: the check of the browser alone.
- [x] Replace the page whole or not at all in `tools/importers.py`, with `save()` of the kit. Done when: a refused rename, a full disk and a run that is killed while it writes leave the old page byte for byte. Cheaper substitute: writing into it.
- [x] Keep the sentences that people write in `tools/importers.py`, so that the page has one maker. Done when: D01 T01 §11 names that place for the answers of Impossible OS and Impossible Brand, and a repair keeps them. Cheaper substitute: a page with a part by hand that the next run takes away.
- [x] Name the page in `guides` of `family.json`. Done when: a build of the website has `docs/who-uses-them/`, it can be reached from Guides, and the check of the browsers passes on it at every width, in both lights, by keyboard and without a program. Cheaper substitute: a file that only GitHub shows.
- [x] Give `tools/drift.py` the row `importers` in `family.json`, of the kind `made`. Done when: `python3 tools/drift.py` names it `in step`, a page of yesterday is made again by `--repair`, and a changed copy stays a fault after the repair and leaves the page as it was, until the copy is right again: then the same run is green. Cheaper substitute: a person who runs the tool.
- [x] Send each fault that the first true run finds to its owner with `helio ask`. Done when: the run file has the number of each request, or says that there was no fault. A fault that is open keeps this section open. Cheaper substitute: a red check that nobody reads.
- [x] Commit: `family: every importer named and compared`

**Test checkpoint:** `python3 tools/drift.py` exits 0 and has a row for the importers, `docs/who-uses-them.md` has a line for every row of the list, both lights each, and a planted change in one light of one copy makes `python3 tools/importers.py` end with 1 and name it.

> **Verified:** 2026-12-27 | §18 | 54608505f55174830515ea5d3b005a849c96f7cd
> **Review:** `docs/reviews/d01-t01-s18.json`

## Verification

- Every design of `manifest.json` can be seen and taken on the live website in every size.
- The live website equals a build of `main`, file by file (`python3 tools/drift.py --built build/site --live-only`).
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
