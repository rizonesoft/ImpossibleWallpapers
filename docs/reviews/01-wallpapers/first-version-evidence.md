# The first version: what was seen and what each test says

The evidence behind [`first-version.md`](first-version.md), one result per line. Seen on 2026-12-24.

## Each repair taken back alone

In a copy of the repository one repair at a time was taken back, and its test was run. The first word after the name says to what: `original` is the text of `bdc493f`, and `part of the repair out` is a condition of a new tool that no old text has. All 40 fail by an assertion about that fault, quoted here. With the repairs in place the same tests pass. `Round 1` counts the findings of that round in `D01-T01-s1.md`.

- **B1 S9 S21** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: the browser is not in full screen`
- **B2 S3 S20 T23** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: nothing says that a picture did not come`
- **B3 S2 T24** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: Cannot set properties of null (setting 'checked')`
- **S11 T28** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: Failed to execute 'querySelector' on 'Document': 'input[name=design][value=3d]' is not a valid selector.`
- **S13 T25** (original), `tools/website.py`, `product.mjs in Chromium`: `chromium: a picture of the list is no link`
- **S15** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: full screen does not begin with the default`
- **S23** (no test before; the line broken), `site/walls.js`, `product.mjs in Chromium`: `chromium: the line does not reach the night`
- **S28** (original), `site/walls.js`, `product.mjs in Chromium`: `chromium: the screens show two designs`
- **B7** (original), `site/index.html`, `product.mjs in Firefox`: `firefox: a reload keeps silk,0`
- **S1 S7 S8 B5** (original file), `.github/workflows/pages.yml`, `Which`: `AssertionError: 'COMMIT: ${{ inputs.commit || github.event.workflow_run.head_sha }}' not found in 'name: Site\n\n# The website is built from a comm ...`
- **S1 S7 S8 B5, an older commit** (part of the repair out), `tools/publish.py`, `Which`: `AssertionError: 'b' is not None`
- **S1 S7 S8 B5, an untested commit** (part of the repair out), `tools/publish.py`, `Which`: `AssertionError: 'e' != 'c'`
- **S4 T14** (original file), `.github/workflows/drift.yml`, `Repairs`: `AssertionError: 'python3 tools/repairs.py' not found in 'name: Drift\n\n# Every six hours everything taken, made or published here is compared with ...`
- **S4 T14, a path** (part of the repair out), `tools/repairs.py`, `Repairs`: `AssertionError: Lists differ: ['tools/common/link is no plain file (120000)'] != ['.github/x.yml belongs to no row that is r[99 chars]00)']`
- **S4 T14, a link** (part of the repair out), `tools/repairs.py`, `Repairs`: `AssertionError: Lists differ: ['.gi[79 chars]at is repaired'] != ['.gi[79 chars]at is repaired', 'tools/common/link is no plain file (120000)']`
- **T17** (original), `tools/windows_host.py`, `Windows`: `AssertionError: 'SessionId -eq $mine' not found in '[Environment]::UserInteractive -and [bool](Get-Process explorer -ErrorAction SilentlyContinue)'`
- **T17, the PATH of Windows** (original), `tools/windows_host.py`, `Windows`: `AssertionError: 'powershell.exe' != '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'`
- **T18** (original), `tools/windows_host.py`, `Windows`: `AssertionError: False is not True`
- **T11** (original: no check of the JSON), `tools/cuts.py`, `Broken.test_a_manifest_that_is_no_json`: `AssertionError: 'manifest.json is no JSON' not found in 'Traceback (most recent call last):\n  File "tools/cuts.py", line 216, in <module>\n    sys ...`
- **T11 T27** (original: no check of the fields), `tools/cuts.py`, `Broken.test_a_manifest_with_a_fault_in_its_last_design`: `AssertionError: 0 not found in (1, 2) : ("vesper has no right 'title'", ['tools/cuts.py'], '20 pictures match\n')`
- **S25** (original: half a focus passes), `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **T12 T21** (original: nothing decoded), `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg is no whole JPEG' not found in 'web/silk-light-1920.jpg is not the cut of wallpapers/silk-light.jpg\nwe ...`
- **T21, a PNG** (original: any format), `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg is no whole JPEG' not found in 'web/vesper-dark-1920.jpg is not the cut of wallpapers/vesper-dark.jpg\n ...`
- **T22** (original: tags pass), `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg carries exif' not found in 'web/vesper-dark-1920.jpg is not the cut of wallpapers/vesper-dark.jpg\nweb/ ...`
- **T15** (original: the build asks no check), `tools/website.py`, `Broken.test_a_cut_of_another_picture_is_refused_although_its_digest_is_right`: `AssertionError: 0 not found in (1, 2) : ('is not the cut of', ['tools/website.py', '--out', 'build/site'], '58 files, 10.0 MB, commit 9d150fd\n')`
- **T19** (original: only the digest), `tools/cuts.py`, `Broken.test_a_cut_of_another_picture_is_refused_although_its_digest_is_right`: `AssertionError: 0 not found in (1, 2) : ('is not the cut of', ['tools/cuts.py'], '20 pictures match\n')`
- **T20** (original: any size), `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **S24** (no test before; written in place), `tools/cuts.py`, `Broken.test_a_write_that_breaks_off_leaves_every_file_whole`: `AssertionError: Tuples differ: (dict[1269 chars]ight-tablet.jpg', 'web/strata-light-640.jpg', [259 chars]9f6') != (dict[1269 chars]ight-1920.jpg', ...`
- **T29** (original), `tools/website.py`, `Downloads.test_any_number_of_designs_has_a_word_or_digits`: `AssertionError: an eleventh design ends the build: tuple index out of range`
- **S12** (original file), `docs/use.md`, `Downloads.test_the_credit_names_the_pictures_the_licence_and_a_change`: `AssertionError: Lists differ: [] != [True, True]`
- **S14** (original), `tools/website.py`, `Downloads.test_every_link_leads_to_the_picture_it_names`: `AssertionError: '<span class="sr">#aebdf2</span>' not found in '<!doctype html>\n<html lang="en" data-commit="38ddddc">\n<head>\n<meta charset="utf ...`
- **Round 1, 1** (as at 9140717: damage passes), `tools/cuts.py`, `Broken.test_damage_inside_a_cut_is_refused_although_its_digest_is_right`: `AssertionError: [] is not true : 83551`
- **Round 1, 2** (as at 9140717), `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **Round 1, 3** (as at 9140717), `tools/publish.py`, `Which`: `AssertionError: 'd' != 'e'`
- **Round 1, 4** (as at 9140717), `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **Round 1, 5** (as at 9140717), `site/walls.js`, `product.mjs in Chromium`: `chromium: nothing says that a small picture did not come`
- **Round 1, 6** (as at 9140717), `site/walls.js`, `product.mjs in Chromium`: `chromium: tideglass is not shown`
- **Round 1, 7** (as at 9140717), `tools/readme.py`, `Broken.test_the_readme_names_a_broken_manifest`: `AssertionError: "manifest.json: it has no right 'default'" not found in 'Traceback (most recent call last):\n  File "tools/readme.py", line 24, in ...`
- **B8** (original), `site/walls.js`, the step of `product.mjs` that closes one picture and opens the next at once, in Chromium: `a picture opened right after another is lost: true, false`
- **B9** (original), `site/walls.js`, `controls.mjs in Chromium`, keyboard: `waited in vain after the first design of all fails`

## Each picture that was looked at

Made by `check.mjs build/site --all --every --pictures build/pictures`, before the repairs at `bdc493f` and after them at `214c1c6`. B4 is one sentence of `/docs/designs/`: by day "a desktop has to draw its labels dark or give them a shadow", while `docs/quality.md` had measured that white labels with a shadow can be read on no day picture. After, none shows a fault.

| Picture | Page | Width | Light | Before | After |
| --- | --- | --- | --- | --- | --- |
| `--390-light.png` | `/` | 390 | light | no fault | no fault |
| `--390-dark.png` | `/` | 390 | dark | no fault | no fault |
| `--1280-light.png` | `/` | 1280 | light | no fault | no fault |
| `--1280-dark.png` | `/` | 1280 | dark | no fault | no fault |
| `-docs--390-light.png` | `/docs/` | 390 | light | no fault | no fault |
| `-docs--390-dark.png` | `/docs/` | 390 | dark | no fault | no fault |
| `-docs--1280-light.png` | `/docs/` | 1280 | light | no fault | no fault |
| `-docs--1280-dark.png` | `/docs/` | 1280 | dark | no fault | no fault |
| `-docs-use--390-light.png` | `/docs/use/` | 390 | light | no fault | no fault |
| `-docs-use--390-dark.png` | `/docs/use/` | 390 | dark | no fault | no fault |
| `-docs-use--1280-light.png` | `/docs/use/` | 1280 | light | no fault | no fault |
| `-docs-use--1280-dark.png` | `/docs/use/` | 1280 | dark | no fault | no fault |
| `-docs-designs--390-light.png` | `/docs/designs/` | 390 | light | B4 | no fault |
| `-docs-designs--390-dark.png` | `/docs/designs/` | 390 | dark | B4 | no fault |
| `-docs-designs--1280-light.png` | `/docs/designs/` | 1280 | light | B4 | no fault |
| `-docs-designs--1280-dark.png` | `/docs/designs/` | 1280 | dark | B4 | no fault |
| `-docs-sizes--390-light.png` | `/docs/sizes/` | 390 | light | no fault | no fault |
| `-docs-sizes--390-dark.png` | `/docs/sizes/` | 390 | dark | no fault | no fault |
| `-docs-sizes--1280-light.png` | `/docs/sizes/` | 1280 | light | no fault | no fault |
| `-docs-sizes--1280-dark.png` | `/docs/sizes/` | 1280 | dark | no fault | no fault |
| `-docs-quality--390-light.png` | `/docs/quality/` | 390 | light | no fault | no fault |
| `-docs-quality--390-dark.png` | `/docs/quality/` | 390 | dark | no fault | no fault |
| `-docs-quality--1280-light.png` | `/docs/quality/` | 1280 | light | no fault | no fault |
| `-docs-quality--1280-dark.png` | `/docs/quality/` | 1280 | dark | no fault | no fault |
| `-404-html-390-light.png` | `/404.html` | 390 | light | no fault | no fault |
| `-404-html-390-dark.png` | `/404.html` | 390 | dark | no fault | no fault |
| `-404-html-1280-light.png` | `/404.html` | 1280 | light | no fault | no fault |
| `-404-html-1280-dark.png` | `/404.html` | 1280 | dark | no fault | no fault |

Besides these the first page after the repairs, light: Chromium, Firefox and WebKit at 390, 800 and 1280 pixels each, nine pictures, no fault.

## Each control, by each input, in every engine

The steps of `tools/browser/controls.mjs`, which `check.mjs` runs on every push: mouse and keyboard at 1280 x 900, touch at 390 x 844, each with full screen allowed (light) and refused (dark), in Chromium, Firefox and WebKit. 576 steps, no difference: what was seen is what was expected, word for word. A row stands for all inputs and engines; `allowed` and `refused` are the full screen.

| Scenario | Expected and seen | Focus afterwards |
| --- | --- | --- |
| Full screen button, open, allowed | silk-dark.jpg, full screen | Close |
| Full screen button, close | closed | the button |
| Silk for the day, open, allowed | silk-light.jpg, full screen | Close |
| Silk for the day, close | closed | the same picture |
| Silk for the night, open, allowed | silk-dark.jpg, full screen | Close |
| Silk for the night, close | closed | the same picture |
| Vesper for the day, open, allowed | vesper-light.jpg, full screen | Close |
| Vesper for the day, close | closed | the same picture |
| Vesper for the night, open, allowed | vesper-dark.jpg, full screen | Close |
| Vesper for the night, close | closed | the same picture |
| Tideglass for the day, open, allowed | tideglass-light.jpg, full screen | Close |
| Tideglass for the day, close | closed | the same picture |
| Tideglass for the night, open, allowed | tideglass-dark.jpg, full screen | Close |
| Tideglass for the night, close | closed | the same picture |
| Faultline for the day, open, allowed | faultline-light.jpg, full screen | Close |
| Faultline for the day, close | closed | the same picture |
| Faultline for the night, open, allowed | faultline-dark.jpg, full screen | Close |
| Faultline for the night, close | closed | the same picture |
| Strata for the day, open, allowed | strata-light.jpg, full screen | Close |
| Strata for the day, close | closed | the same picture |
| Strata for the night, open, allowed | strata-dark.jpg, full screen | Close |
| Strata for the night, close | closed | the same picture |
| the line | moved, and the picture with it | the line; after a touch where it was |
| the desktop | hidden | the switch |
| the desktop | shown | the switch |
| a design | vesper, Vesper, #vesper, #try-vesper, four screens | the tile Vesper |
| a design whose picture fails | vesper, Vesper, #vesper, #try-vesper, four screens | the tile Tideglass |
| the same design again | tideglass, Tideglass, #tideglass, #try-tideglass, four screens | the tile Tideglass |
| the download button | #tideglass, in sight, tideglass on the desktop | the page |
| the address of a trial | strata, Strata, #strata, #try-strata, four screens | the page |
| back to a download | #tideglass, in sight, strata on the desktop | the page |
| the address of a download | #faultline, in sight, silk on the desktop | the page |
| Full screen button, open, refused | silk-dark.jpg, full window | Close |
| Silk for the day, open, refused | silk-light.jpg, full window | Close |
| Silk for the night, open, refused | silk-dark.jpg, full window | Close |
| Vesper for the day, open, refused | vesper-light.jpg, full window | Close |
| Vesper for the night, open, refused | vesper-dark.jpg, full window | Close |
| Tideglass for the day, open, refused | tideglass-light.jpg, full window | Close |
| Tideglass for the night, open, refused | tideglass-dark.jpg, full window | Close |
| Faultline for the day, open, refused | faultline-light.jpg, full window | Close |
| Faultline for the night, open, refused | faultline-dark.jpg, full window | Close |
| Strata for the day, open, refused | strata-light.jpg, full window | Close |
| Strata for the night, open, refused | strata-dark.jpg, full window | Close |

- **WebKit as a phone** has no full screen for a part of a page, so it fills the window there, as when it is refused.
- **Refused, by keyboard:** Escape closes the picture; in the other cases Close does.
- **The row of a design** reads: on the desktop, its name, the address of its download button, the address of the page, and the four small screens.
- **A design whose picture fails** says `could not be loaded` in the line that a screen reader hears, and the focus stays on its tile, so the same press asks again.

More steps, in `tools/browser/product.mjs`, in the three engines:

| Scenario | Expected and seen | Focus afterwards |
| --- | --- | --- |
| A small screen's picture fails | the old design on all screens, `could not be loaded` | the tile |
| The first design fails | `could not be loaded`; a press on its tile loads it | the tile |
| Two choices, the first one's pictures come late | the second choice stays | the tile of the second |
| `/#try-constructor`, `toString`, `__proto__`, `<img>` | the default, no error | the page |
| A reload without a design in the address | the default, the line in the middle | the page |
| A design whose name begins with a number | is shown | the tile |

## The shared header

| Control or page | Seen |
| --- | --- |
| Menu, 390 pixels | named `Menu`, a button that says `expanded`; Enter and touch open it, the focus stays on it |
| Menu, Escape | stays open; asked in `1798143275025030-bb5a54` |
| Light and dark | named `Switch light and dark`; the focus stays on it |
| After a reload, and on `/docs/use/` | the chosen theme stays |
| Storage refused | the button works for the page that is open |
| `/`, scripts off | heading and links of the header are there, neither button is |
| `/docs/`, scripts off | heading and links of the header are there, neither button is |
| `/docs/use/`, scripts off | heading and links of the header are there, neither button is |
| `/docs/designs/`, scripts off | heading and links of the header are there, neither button is |
| `/docs/sizes/`, scripts off | heading and links of the header are there, neither button is |
| `/docs/quality/`, scripts off | heading and links of the header are there, neither button is |
| `/404.html`, scripts off | heading and links of the header are there, neither button is |

## Runs on GitHub after the push of `7c52842`

- [Tests 51662103128](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51662103128): success.
- [Site 51662254409](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51662254409): the first run of the changed `pages.yml`. Its job `which` ran `tools/publish.py` and said `7c528429d63e862c20810358e3c7cf0c21737f77 is published: its tests passed`; build, deploy and proof followed, success.
- [Drift 51663024883](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51663024883): the first run of the changed `drift.yml`. It found no difference, so propose, tests, land and site were skipped; success.
- `python3 tools/drift.py --built build/site --live-only`: `website: in step`, exit 0, against a build of `7c52842`.

## Runs on GitHub for the repaired commit `b1cc48f`

- [Tests 51667832448](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51667832448): success.
- [Site 51667992707](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51667992707): build with the check in three browsers, deploy and read back, success. The run before it, [51667064970](https://github.com/rizonesoft/ImpossibleWallpapers/actions/runs/51667064970) at `aa9ffb7`, was red by B8, and nothing was published.
- `python3 tools/drift.py --built build/site --live-only`: `website: in step`, exit 0, against a build of `b1cc48f`, the last commit that changes the page, its tools or its tests.
