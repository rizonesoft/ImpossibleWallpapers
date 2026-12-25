# D01 T01 §3: views of a desktop, measured for every design

## Plan self-check:

1. Each `Done when:` names a test of `tests/test_views.py` or a command; a bright patch, a wrong label in the manifest and three spoilt surfaces each have to fail there.
2. Refusals have a name and end with 1, a picture that cannot be read with 2. Writes go through a temporary file and a rename (`cuts.place`).
3. The old report had the icons at the right with white labels and a shadow, and only Silk by night passed there. Here they stand at the left, where Windows, KDE and Impossible OS put them, and the label may be dark. That is a change of the question, and `docs/quality.md` says so.
4. The formula of contrast is read in WCAG 2.2, 1.4.3 and its definition of relative luminance; Pillow's `resize` with `box` and `Image.Resampling.BILINEAR`, and numpy's `diff` and `median`, in their documentation.
5. `tools/views.py` and `tests/test_views.py` do not exist yet. `manifest.json`, `tools/cuts.py`, `tools/readme.py`, `family.json`, `requirements.txt`, `docs/quality.md`, `docs/use.md` and `docs/designs.md` are there and are changed.
6. `labels` is a new key beside the others of a design; whoever reads the manifest today finds everything as before. No address of the website changes.
7. Malformed input: a damaged JPEG, one with a side over 8192, a manifest without `labels` or with a wrong kind of value, a picture on which neither label can be read.
8. One run writes at a time. Two threads measure, so the ten pictures take less than a minute and about 600 MB.
9. Everything runs on Linux only.
10. Pictures that are named by hand with `--surface` are only read. `--out` writes under `build/` only.
11. Each item has one action, a path in backticks, a `Done when:` and a cheaper substitute.
12. A run that fails writes nothing, and the same run can be started again.
13. The threat model names systems, versions, writers, killed runs, links, sizes of pictures and people who slip.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T00:03:30Z
- Candidate: 97b1db032ab07bf94b42104149b70a61509b1579
- Effort: medium
- Lenses: plan
- Lines: 28
- Digest: 01ad25c606ebefc5

1. **P1.** The contrast measurement has no reproducible label geometry. §3 lines 137-138 must specify the five label positions, measurement masks, scaling, shadow treatment, resampling and handling of wholly uncovered labels. Define the minimum across all measured views and test it independently. Path: A desktop importer uses the published colour for labels that occupy different pixels from those measured. Evidence: traced `2bd25c6:docs/quality/wallpapers.md:15,27-31`. The historical proof measured three right-hand labels with glyph coverage and shadows. It cannot establish the proposed five left-hand measurements.

2. **P1.** The plan assumes every existing picture supports one readable colour. §3 lines 138-140 must establish feasibility against all ten masters using the specified geometry and assign a remedy if neither colour reaches 4.5:1 across every view. Require fixtures where white fails, dark fails, both fail, and different views require opposite colours. Path: An existing or replacement design has both bright and dark areas beneath labels. Evidence: traced `docs/quality.md:17` and `2bd25c6:docs/quality/wallpapers.md:29-31`. The previous assessment recorded failures and recommended evaluating a backing. §4 depends on §3, so deferring a necessary picture repair there creates a dependency cycle.

3. **P1.** The two-file failure guarantee has no implementation or proof. §3 lines 130, 135 and 140 divide publication between two commands. Specify a coherent publication and recovery mechanism, including interruption between replacements, or explicitly revise the guarantee to individually atomic files with detectable disagreement and recovery. Test interrupted writes, full disks, refused replacements and successful retries against both files. Path: A maintainer regenerates labels and the process dies after publishing the manifest. Evidence: traced `tools/readme.py:24-28` and `tools/common/readme.py:43-49`. The existing writer directly writes its target and supplies no transaction across files.

4. **P1.** The JPEG refusal promise lacks a viable validation contract. §3 lines 130 and 137-140 must distinguish header-detectable damage from corruption discovered during decoding, enforce both dimension limits before pixel allocation, and require named failures across every input-taking command. Test truncated and corrupt JPEGs, disguised formats, 8192 versus 8193 on either axis, and a bad last picture. Path: A contributor exports an oversized or partially saved master. Evidence: traced `tools/cuts.py:77-87`. The existing reader converts to RGB immediately after opening. The proposed blanket guarantee of detecting arbitrary damage before whole decoding needs correction.

5. **P1.** Surface defects can escape the push check. §3 lines 125, 139-143 must require `--check` to run surface validation against every current master and propagate failures through CI. Exercise each defective fixture through that actual command with otherwise consistent metadata. Path: A contributor commits a newly compressed master with renewed digests and correct label values. Evidence: traced `docs/quality.md:7,13` and `.github/workflows/tests.yml:29-31`. The workflow runs discovered tests, while the section only explicitly requires the surface fixtures through `--surface`.

6. **P1.** The bright-patch checkpoint can pass for the wrong reason. §3 lines 138 and 143 must require an otherwise valid fixture with consistent digests, a contrast-specific diagnostic, the expected failing view and label, and a passing control with the patch outside the mask. Include the fifth label and doubled 4K geometry. Path: A changed JPEG fails ordinary integrity checking while contrast measurement is absent or broken. Evidence: traced `tools/cuts.py:149-161` and `tests/test_wallpapers.py:57-64`. Existing integrity checks already reject changed pictures.

7. **P2.** Output and input containment have no negative tests. §3 lines 130, 137 and 139 must define repository-relative named inputs and output containment after path resolution. Test traversal, absolute paths outside the allowed roots, an existing file in place of a directory, and an unwritable destination. Require actionable errors and unchanged unrelated files. Path: A maintainer supplies an incorrect `--out` directory or names a picture outside the checkout. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:130,137,139`. The output restriction appears only in the task description, and named surface inputs have no corresponding acceptance condition.

8. **P2.** The persisted label contract and repair workflow are incomplete. §3 lines 135 and 140 must define the per-light keys, colour representation, contrast precision and rounding, validation rules, generation order and read-back. Require a successful write, independent reread, unchanged existing manifest fields, idempotent rerun, detection of a stale table, and successful regeneration through the actual family commands. Path: An importer reads a different light's value or a maintainer repairs stale metadata. Evidence: traced `family.json:235-259`, `tools/readme.py:11-26` and `tools/common/readme.py:43-49`. The existing `readme` row owns only `README.md`, and its generator has no quality-document target.

9. **P2.** A clean CI installation lacks the proposed numerical dependency. §3 lines 130 and 134 must add a compatible pinned NumPy requirement before implementing or importing the measurements, with a clean-install test run. Path: GitHub installs the repository requirements on its Python 3.13 runner. Evidence: ran `git show 97b1db0:requirements.txt` and found only `markdown==3.10.2` and `pillow==13.0.0`. `.github/workflows/tests.yml:26-31` installs that file before discovery.

10. **P2.** Counting views does not prove that the exported set is correct. §3 lines 134 and 137 must require the exact 17 distinct outputs per master, their dimensions, design and light association, and reopened pixel comparisons for each mode and resolution, including a smaller desktop, native size and larger desktop. Path: A maintainer inspects a directory containing duplicated modes, swapped lights or stale output from an earlier run. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:134,137` and `2bd25c6:docs/quality/wallpapers.md:27`. The existing examples establish selected geometry, while the acceptance count permits duplicated or incorrectly exported views.

11. **P2.** The next section consumes an unowned command. §3 lines 134-140 must implement and test `tools/views.py --same` before §4 uses it, or assign its creation explicitly to the beginning of §4. Define the comparison inputs, scaling, tolerance and failure diagnostics. Path: The first 4K replacement is submitted for comparison. Evidence: ran `git grep -n -e '--same' 97b1db0 -- todo/01-wallpapers/TODO-01-wallpapers.md`. Its only occurrences are §4 lines 159 and 166, both consumers.

12. **P3.** Failure reports lack visual localization. §3 lines 138-139 should outperform [ImageMagick Compare](https://imagemagick.org/compare/) for this specialized job by reporting the offending coordinates, view, measured value and limit, with an optional marked crop under `build/`. That would let a designer locate and correct a five-pixel failure in one run. Test the reported coordinates against a known planted defect.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1, the five cells, the scale, no shadow, pixels beside the picture and the lowest value, each defined, in 7090272
- Planned: gap 2, all ten originals pass today by the sketch of this section, with 5.6:1 as the lowest, and four grounds are tested, in 7090272
- Planned: gap 3, each file whole for itself, a table that was not reached named and completed by the same command, in 7090272
- Planned: gap 4, size by the header and damage while decoding, with five kinds of bad files for every command, in 7090272
- Planned: gap 5, the check of every push reads the surface too, with a manifest renewed for the spoilt picture, in 7090272
- Planned: gap 6, the patch in the first and fifth cell and at 4K, its view and pixel named, and a patch beside the cells that passes, in 7090272
- Planned: gap 7, files named by hand inside the repository, a new folder under build/, and three refusals, in 7090272
- Planned: gap 8, the keys, their kinds, the decimal, reading back, a second run and the repair by the family commands, in 7090272
- Planned: gap 9, numpy pinned in requirements.txt and tested on a clean runner, in 7090272
- Planned: gap 10, names, sizes and pixels of the files that --out made, opened again, in 7090272
- Planned: gap 11, --same is made and tested at the beginning of §4, in 7090272
- Planned: gap 12, picture, view, cell, pixel, value and limit in each fault, in 7090272
