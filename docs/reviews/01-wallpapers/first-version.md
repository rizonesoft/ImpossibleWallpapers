# The first version, read and used

Read by the pinned reviewer (astra, `gpt-6.3-astra` through `scripts/review-dispatch.py`) and used in browsers by the author of the repairs on 2026-12-24, at commit `bdc493f`. The code is the same as at `d25012c`, the version that was online; only the family list in `family.json` had grown. The repairs are commit `214c1c6`, and what the review of those repairs found is repaired in the commit after it (`D01-T01-s1.md`, Round 1). Every picture, control, test and run by itself: [`first-version-evidence.md`](first-version-evidence.md).

## What was read

- **Tools (T):** `tools/website.py`, `tools/cuts.py`, `tools/readme.py`, `tools/drift.py`, `tools/windows_host.py`, `tools/common/shell.py`, `tools/common/readme.py`, `tools/common/drift.py`, `tools/common/issue.py`, `family.json`, `manifest.json`, `README.md`, `requirements.txt`, against `design/SPEC.md`, `docs/quality.md` and `docs/sizes.md`.
- **Website (S):** `site/`, `tools/common/site/`, `tools/browser/product.mjs`, `tools/common/browser/check.mjs`, `serve.mjs`, `install.sh`, `tests/`, `tools/common/test_common.py`, the four guides and the three workflows.
- **Browser (B):** every page and control, in Chromium 390 and 1280 pixels, light and dark.

## Repaired here

Each is true. Each P1 and P2 has a test whose own words appear when only its repair is taken back; `first-version-evidence.md` quotes them one by one.

1. **B1, S9, S21 (P1), `site/walls.js:19`:** full screen never worked. Seen on `/`, 1280, light, by a press on Full screen: Chromium `TypeError: Dialog elements are invalid`, Firefox `Fullscreen request denied`, and the script hid it. The part inside the dialog now fills the screen. Test: `product.mjs`, `document.fullscreenElement`, its close, Escape, the focus afterwards, and a refused request.
2. **B2, S3, S20, T23 (P1), `site/walls.js:10-15`:** a picture that did not come took the place of the working one. Now the old pair, its name, download and address stay, the status line says so, and a second choice asks again. Test: `product.mjs`, a request broken off and then let through, and an answer that comes late.
3. **B3, S2, T24 (P1), `site/walls.js:32`:** `/#try-constructor` broke the script. Test: `product.mjs` with `constructor`, `toString` and `__proto__`.
4. **S1, S7, S8, B5 (P1), `.github/workflows/pages.yml:26-43`:** publication by hand did not ask for tests, a run of the tests by hand published nothing, and a tested commit was lost when another without tests came on top. `tools/publish.py` now chooses. Test: `tests/test_publish.py`, `Which`.
5. **S4, T14 (P1), `.github/workflows/drift.yml:80-90`:** a repair made by programs that had just been copied went to `main` unread. `tools/repairs.py` of the starting commit now lets through only plain files of rows that are repaired. Test: `Repairs`, with a real git index.
6. **T11, T27, S25 (P1), `tools/cuts.py`, `tools/website.py`:** a broken manifest gave a traceback or passed. Tests: `Broken`, 14 faults, by the check, `--write` and the build.
7. **T12, T21, T22 (P1), `tools/cuts.py:23-47`:** a picture cut short, damaged, tagged or no JPEG passed, also with a right digest. Every picture is decoded now, and damage that still decodes is found in a cut because its bytes differ. In a new original it cannot be told from the art by this check: a person looks, and §3 measures seams and blocks. Pillow is in `requirements.txt`, so GitHub runs these tests too.
8. **T15 (P1), `tools/website.py:24-38`:** the build took pictures that the check refuses. It asks the same check now.
9. **T19 (P1), `tools/cuts.py:61`:** a cut of another picture passed when its digest was renewed. The check makes each cut again and asks for the same bytes; the Pillow of `requirements.txt` gives them for all 40.
10. **T20 (P1), `tools/cuts.py:33`:** a cut larger than its original was made. It is refused.
11. **S24 (P2), `tools/cuts.py:87-92`:** writes that break off had no test. Test: broken off at a cut, at the last cut and at the manifest; every file whole, and a second run ends in agreement.
12. **S11, T28 (P2), `site/walls.js:9`:** a design named `3d` broke the choice. The value is quoted.
13. **S12 (P2), `docs/use.md:43`:** the credit named no licence address and no change. Both are there.
14. **S13, T25 (P2), `tools/website.py:57`:** ten buttons did nothing without scripts. They are links to the originals. Test: `product.mjs` with scripts off: 40 downloads, 10 pictures, no idle control.
15. **S14 (P2), `tools/website.py:59`:** a screen reader could not get the colours. They are a list with their values. Test: `Downloads`.
16. **S15 (P2), `site/walls.js:28`:** with the line in the middle, full screen showed the day although the default is the night. `manifest.json` decides now.
17. **S23 (P2), `tools/browser/product.mjs:12`:** arrow keys, dragging and touch had no test. They have.
18. **S28 (P2), `site/walls.js:10`:** a choice that was overtaken still changed the small screens. Now nothing on the page changes until all six pictures of the newest choice can be drawn. The six are still loaded for an overtaken choice; most come from the cache.
19. **T17, T18 (P2), `tools/windows_host.py:12`:** the desktop of another session counted, and an answer in another code page broke off. Found besides: without the `PATH` of Windows the probe always said no. Test: `Windows`.
20. **T29 (P2), `tools/website.py:61`:** an eleventh design ended the build. Its number is written in digits.
21. **B4, T26, T38, S16, S18, S19, S29, T31, T40 (P3):** texts that promised checks nobody makes, a contradiction about labels on `/docs/designs/` (B4), fixed numbers and a fixed default in tests, a copy of the whole repository in one test, rows of the README over 120 characters, and an original decoded four times. Repaired.

22. **B7 (P2), `site/index.html:12`:** Firefox kept the pressed tile and the place of the line over a reload, while the page showed the default. Found by the new test. The page no longer lets it.

23. **B8 (P2), `site/walls.js:38`:** a picture opened in the moment after another was closed stayed black: the browser tells of the close later, and that took the new picture away. Found by `controls.mjs` on GitHub ([Site 51667064970](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51667064970), red, so nothing was published). Test: `product.mjs`, `a picture opened right after another is lost: true, false` before the repair, silent after it.

24. **B9 (P2), `site/walls.js:31`:** when the first design does not load, the page says `Choose it again to retry`, and in Chromium the space bar on its tile did nothing, because the tile is chosen already. Found by `controls.mjs` when it went through the failures by keyboard. Test: `controls.mjs`, `its own tile again by keyboard`; without the repair: `waited in vain after the first design of all fails`.

## Judged false or left as it is

- **T16, a lost cut is not made again by `drift.yml`: false.** `tools/drift.py` names the lost file, and `python3 tools/cuts.py --write` makes the same bytes again. A scheduled repair would also cover up why a file went away, so a person runs it.
- **T39, each picture is read twice: no fault.** The second read is a decode, which needs the bytes; the whole check of 50 pictures takes 2.8 s.
- **B6, the table of sizes scrolls inside itself at 390 pixels: no fault.** The page does not.

## Asked of Impossible Icons, not repaired yet

These promises do not hold until the owner of `tools/common/` has answered; §13 adopts the answers.

- `1798143274864256-ea7fc1`: writes that break off. T1, T2, T4, T34.
- `1798143274925900-6cae63`: wrong answers from outside. T3, T8, T9, T10, T30, T41.
- `1798143274963978-173098`: checks that pass without checking. T5, T6, T7, T13, S10, T32, T33, T35, T36, T37, S26, S27, and `main()` of `issue.py`.
- `1798143275025030-bb5a54`: the browser check and the menu. S5, S6, S17, S22, WebKit's missing libraries, and Escape.
- `1798145094070929-90e63d`: a trace of each scenario that fails in the browser check. A wish of the completion review, no fault.

T3 and T8 are P1 by the reviewer. Until then `tools/repairs.py` keeps such a repair away from `main` on GitHub when it leaves the folders of a row; a deletion inside them is still possible and is seen by the tests that run before it lands.

## What was seen in the browser

- **Pages:** `node tools/common/browser/check.mjs build/site --all --every --pictures build/pictures` made 28 pictures, before and after the repairs: the first page, the guides, the four guides themselves and the page that is not there, at 390 and 1280 pixels, light and dark. All were looked at both times. Before: one false sentence (B4). After: none. The first page was also looked at in Chromium, Firefox and WebKit at 390, 800 and 1280 pixels. The check after the repairs: `7 pages, chromium, firefox, webkit: all right`.
- **WebKit** does not start on this computer without more libraries, so all three engines ran in `mcr.microsoft.com/playwright:v1.63.0-noble` without a network.
- **Controls:** the line, the designs, the desktop, both kinds of address, the back button, late pictures, and full screen with its close were used as `design/SPEC.md` promises; what differed is B1 to B3. The focus returns to the control that opened a picture. Every control has a name.
- **Header:** at 390 pixels the menu opens and closes and has a name and a state; Escape does not close it (asked). Light and dark stay after a reload and on other pages, and still work when storage is refused. With scripts off the links of the menu are there, and the two buttons are not.
- **Downloads:** 40 links, each the picture its label names, and a ZIP with ten originals and the licence. Test: `Downloads`.

## The promises of `family.json`, broken on purpose

In a clone, with `python3 tools/drift.py` and `--repair`. For the last two rows the function that asks outside was replaced by one that answers wrongly, with a digest over all files before and after:

| Row | Broken | State | After `--repair` |
| --- | --- | --- | --- |
| identity, icons of the preview, site kit | changed, deleted | changed | the same bytes |
| readme, family | an old one | changed | the same bytes |
| pictures | changed, lost | changed, named | left |
| website | an old page | changed, named | left; `pages.yml` publishes |
| about | another description | changed, named | left; `--about` writes it |
| links | a dead address | changed, named | left |
| all with a source outside | no answer | unreachable | nothing changed |
| the same | HTML or a list | a traceback in most | nothing changed; asked |

## A red test holds the website back

- [Tests of Impossible Icons at `f75f6a2`](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51426826338) were red: the parts `drawings 2` and `drawings 5` failed and all others passed.
- [Its run of Site](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51427819534) skipped `which`, build, deploy and proof.
- [The next website](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51441382190) was published from `d0a19d5`, a later commit.
- `pages.yml` had the same bytes there as here at `bdc493f`. The condition on the result of the tests is the same after the repair, and `tests/test_publish.py` holds it.

## A difference is repaired, tested, published and read back

[Run 51646317915](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51646317915) found an old `family.json`, made commit `38bd39a`, and its nine jobs (look, propose, tests, land, which, build, deploy, proven, issue) ended well. Since then `drift.yml` and `pages.yml` changed (4 and 5 above); `tests.yml` and `tools/common/` did not. The first runs after the change are in `first-version-evidence.md`.
