# The first version: what was seen and what each test says

The evidence behind [`first-version.md`](first-version.md), one result per line. Seen on 2026-12-24.

## Each repair taken back alone

In a copy of the repository one repair at a time was taken back, and its test was run. All 38 fail by the words quoted here. With the repairs in place the same tests pass: `python3 -m unittest discover -s tests` ends with `OK`, and `tools/browser/product.mjs` says nothing in Chromium, Firefox and WebKit. `Round 1` means the finding of that name in `D01-T01-s1.md`.

- **B1 S9 S21**, `site/walls.js`, `product.mjs in Chromium`: `chromium: the browser is not in full screen`
- **B2 S3 S20 T23**, `site/walls.js`, `product.mjs in Chromium`: `chromium: nothing says that a picture did not come`
- **B3 S2 T24**, `site/walls.js`, `product.mjs in Chromium`: `chromium: Cannot set properties of null (setting 'checked')`
- **S11 T28**, `site/walls.js`, `product.mjs in Chromium`: `chromium: Failed to execute 'querySelector' on 'Document': 'input[name=design][value=3d]' is not a valid selector.`
- **S13 T25**, `tools/website.py`, `product.mjs in Chromium`: `chromium: a picture of the list does not open where full screen is refused`
- **S15**, `site/walls.js`, `product.mjs in Chromium`: `chromium: full screen does not begin with the default`
- **S23**, `site/walls.js`, `product.mjs in Chromium`: `chromium: the line does not reach the night`
- **S28, late pictures**, `site/walls.js`, `product.mjs in Chromium`: `chromium: faultline is not shown`
- **Round 1, small screens**, `site/walls.js`, `product.mjs in Chromium`: `chromium: nothing says that a small picture did not come`
- **Round 1, first design**, `site/walls.js`, `product.mjs in Chromium`: `chromium: tideglass is not shown`
- **B7**, `site/index.html`, `product.mjs in Firefox`: `firefox: a reload keeps silk,0`
- **S1 S7 S8 B5, older commit**, `tools/publish.py`, `Which`: `AssertionError: 'b' is not None`
- **S1 S7 S8 B5, untested commit**, `tools/publish.py`, `Which`: `AssertionError: 'e' != 'c'`
- **S1 S7 S8 B5, workflow**, `.github/workflows/pages.yml`, `Which`: `AssertionError: 'run: python3 tools/publish.py "$COMMIT"' not found in 'name: Site\n\n# The website is built from a commit whose tests passed, test ...`
- **Round 1, drift's commit**, `tools/publish.py`, `Which`: `AssertionError: 'd' != 'e'`
- **S4 T14, path**, `tools/repairs.py`, `Repairs`: `AssertionError: Lists differ: ['tools/common/link is no plain file (120000)'] != ['.github/x.yml belongs to no row that is r[99 chars]00)']`
- **S4 T14, link**, `tools/repairs.py`, `Repairs`: `AssertionError: Lists differ: ['.gi[79 chars]at is repaired'] != ['.gi[79 chars]at is repaired', 'tools/common/link is no plain file (120000)']`
- **T17**, `tools/windows_host.py`, `Windows`: `AssertionError: 'SessionId -eq $mine' not found in '$mine = (Get-Process -Id $PID).SessionId; [Environment]::UserInteractive -and [bool](Get-Proces ...`
- **T18**, `tools/windows_host.py`, `Windows`: `AssertionError: 'text' unexpectedly found in {'stdin': -3, 'capture_output': True, 'text': True, 'timeout': 8}`
- **T17, PATH of Windows**, `tools/windows_host.py`, `Windows`: `AssertionError: 'powershell.exe' != '/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'`
- **T11, no JSON**, `tools/cuts.py`, `Broken.test_a_manifest_that_is_no_json`: `AssertionError: 'manifest.json is no JSON' not found in 'Traceback (most recent call last):\n  File "tools/cuts.py", line 216, in <module>\n    sys ...`
- **T11 T27, last design**, `tools/cuts.py`, `Broken.test_a_manifest_with_a_fault_in_its_last_design`: `AssertionError: 0 not found in (1, 2) : ("vesper has no right 'title'", ['tools/cuts.py'], '20 pictures match\n')`
- **S25, half a focus**, `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **Round 1, schema**, `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **Round 1, missing size**, `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **T20**, `tools/cuts.py`, `Broken.test_every_other_fault_of_a_manifest_is_named`: `AssertionError: Refused not raised`
- **T12 T21, whole decode**, `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg is no whole JPEG' not found in 'web/silk-light-1920.jpg is not the cut of wallpapers/silk-light.jpg\nwe ...`
- **T21, format**, `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg is no whole JPEG' not found in 'web/vesper-dark-1920.jpg is not the cut of wallpapers/vesper-dark.jpg\n ...`
- **T22, tags**, `tools/cuts.py`, `Broken.test_a_damaged_master_is_refused_although_its_digest_is_right`: `AssertionError: 'wallpapers/vesper-dark.jpg carries exif' not found in 'web/vesper-dark-1920.jpg is not the cut of wallpapers/vesper-dark.jpg\nweb/ ...`
- **T15**, `tools/website.py`, `Broken.test_a_cut_of_another_picture_is_refused_although_its_digest_is_right`: `AssertionError: 0 not found in (1, 2) : ('is not the cut of', ['tools/website.py', '--out', 'build/site'], '58 files, 10.0 MB, commit 68786fd\n')`
- **T19**, `tools/cuts.py`, `Broken.test_a_cut_of_another_picture_is_refused_although_its_digest_is_right`: `AssertionError: 0 not found in (1, 2) : ('is not the cut of', ['tools/cuts.py'], '20 pictures match\n')`
- **Round 1, damage in a cut**, `tools/cuts.py`, `Broken.test_damage_inside_a_cut_is_refused_although_its_digest_is_right`: `AssertionError: [] is not true : 83551`
- **S24**, `tools/cuts.py`, `Broken.test_a_write_that_breaks_off_leaves_every_file_whole`: `AssertionError: Tuples differ: (dict[1269 chars]ight-tablet.jpg', 'web/strata-light-640.jpg', [259 chars]9f6') != (dict[1269 chars]ight-1920.jpg', ...`
- **Pillow**, `tools/cuts.py`, `Broken.test_another_pillow_is_named`: `AssertionError: Refused not raised by faults`
- **Round 1, README**, `tools/readme.py`, `Broken.test_the_readme_names_a_broken_manifest`: `AssertionError: "manifest.json: it has no right 'default'" not found in 'Traceback (most recent call last):\n  File "tools/readme.py", line 24, in ...`
- **T29**, `tools/website.py`, `Downloads.test_any_number_of_designs_has_a_word_or_digits`: `AssertionError: Lists differ: ['One', 'Ten', 'Ten', 'Ten'] != ['One', 'Ten', '11', '40']`
- **S12**, `docs/use.md`, `Downloads.test_the_credit_names_the_pictures_the_licence_and_a_change`: `AssertionError: 'cropped' not found in 'Wallpaper: Impossible Wallpapers (https://wallpapers.impossibleos.co), CC BY 4.0 (https://creativecommons.o ...`
- **S14**, `tools/website.py`, `Downloads.test_every_link_leads_to_the_picture_it_names`: `AssertionError: '<span class="sr">#aebdf2</span>' not found in '<!doctype html>\n<html lang="en" data-commit="7c52842">\n<head>\n<meta charset="utf ...`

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

## Each control, by each input, in light and dark

Seen in Chromium: mouse and keyboard at 1280 x 900, touch at 390 x 844. `Focus` is where it stands afterwards. In Firefox and WebKit `product.mjs` uses each kind of control as well, but not each of the ten pictures by each input.

| Control | Input | Theme | Seen | Focus |
| --- | --- | --- | --- | --- |
| line | keyboard | light, dark | at 0 | at |
| line | mouse | light, dark | at 20 | at |
| line | touch | light, dark | at 19 | the page |
| design | all | light, dark | Vesper, #try-vesper | vesper |
| desktop | all | light, dark | shown false | desk |
| full screen | all | light, dark | vesper-dark.jpg, whole screen, focus on Close | full |
| picture 1 | all | light, dark | silk-light.jpg, whole screen, focus on Close | Silk for the day |
| picture 2 | all | light, dark | silk-dark.jpg, whole screen, focus on Close | Silk for the night |
| picture 3 | all | light, dark | vesper-light.jpg, whole screen, focus on Close | Vesper for the day |
| picture 4 | all | light, dark | vesper-dark.jpg, whole screen, focus on Close | Vesper for the night |
| picture 5 | all | light, dark | tideglass-light.jpg, whole screen, focus on Close | Tideglass for the day |
| picture 6 | all | light, dark | tideglass-dark.jpg, whole screen, focus on Close | Tideglass for the night |
| picture 7 | all | light, dark | faultline-light.jpg, whole screen, focus on Close | Faultline for the day |
| picture 8 | all | light, dark | faultline-dark.jpg, whole screen, focus on Close | Faultline for the night |
| picture 9 | all | light, dark | strata-light.jpg, whole screen, focus on Close | Strata for the day |
| picture 10 | all | light, dark | strata-dark.jpg, whole screen, focus on Close | Strata for the night |
| menu | keyboard, touch | light, dark | Menu, expanded true | menu |
| theme | all | light | Switch light and dark gives dark | theme |
| theme | all | dark | Switch light and dark gives light | theme |
| theme after a reload | all | light | dark | not asked |
| theme after a reload | all | dark | light | not asked |
| address #try-silk | all | light, dark | Silk | the page |
| back | all | light, dark | Vesper | the page |

What `design/SPEC.md` promises was seen for each: the line shares the desktop between day and night, a design changes the desktop, all four screens, the name, the download and the address together, and a picture opens over the whole screen and gives the focus back. The two on whose touch the focus goes to the page are the line and an address: neither opens anything.

The cases that a hand cannot make, each a step of `product.mjs` in three engines:

- **Full screen refused:** the window is filled, Escape closes it, and the focus returns.
- **A picture that fails:** the old pair, name, download and address stay, `could not be loaded` is said, and the next press loads it. The same for a small screen's picture and for the first design.
- **Pictures in another order:** the later choice stays.
- **Names every object has** (`constructor`, `toString`, `__proto__`) **and an unknown name:** ignored, no error.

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
