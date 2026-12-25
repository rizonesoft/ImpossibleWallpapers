# D01 T01 §4: originals at 4K for the first five designs

## Plan self-check:

1. Each `Done when:` names a test of `tests/test_views.py` or `tests/test_wallpapers.py`, a command, a sentence in a document or a request with its number.
2. `--same` and `--faults` end as the others do: 1 for a fault, 2 for a refusal. `--faults` makes its folder whole or not at all, as `--out` does.
3. What is there was measured first: Vesper, Tideglass and Faultline agree with their 1672 x 941 files in Impossible Brand at `bcc9eb8` when these are enlarged (1 to 2 levels of 255 apart), so no larger master is lost, and today's files hold no detail above that size.
4. A sketch compared plain enlarging with Real-ESRGAN (BSD-3-Clause) and SwinIR (Apache-2.0) on six places. Alone, each shifts colours and draws dark lines beside bright edges. With tone and colour of today's file, structure above 3 pixels only, and a clamp to the values around each pixel, neither shows.
5. Files: `tools/views.py`, `tools/cuts.py`, `tests/test_views.py`, `tests/test_wallpapers.py`, `manifest.json`, `wallpapers/`, `web/`, `docs/quality.md`, `docs/sizes.md`, `docs/designs.md`, and the made parts of `README.md`.
6. `master` in the manifest grows to 3840 x 2160 and the new cut `2560` holds the old size. No file name or address goes away.
7. Malformed input: a commit that is not there, a design that the commit does not have, a damaged picture in the commit, a folder for the faults that exists or stands outside `build/`.
8. The ten originals grow from about 10 MB to about 30 MB. Whoever wants less takes the cut `2560`.
9. The importers copy when they like; their answers are the matter of §11, which waits for other projects anyway.
10. The model runs outside the repository, once. No test needs it, and no dependency is added.

## Plan review: none

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T02:31:45Z
- Candidate: e85bd92ba9f0ca648401c4c21a777217108e14a5
- Effort: medium
- Lenses: plan
- Skipped: astra (exited 1)
- Lines: 1
- Digest: d0e98b1c73c67d0f

No reviewer returned a plan review. This pass is not an approval.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T02:39:31Z
- Candidate: e85bd92ba9f0ca648401c4c21a777217108e14a5
- Effort: medium
- Lenses: plan
- Lines: 30
- Digest: b450fc7b099986c1

1. **P1.** The proposed 4K originals violate the governing picture specification. Path: Every one of the ten existing pictures undergoes model-assisted enlargement. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:156,172-175` against `design/SPEC.md:23`, which explicitly prohibits enlargement. Resolve the design decision before generating the pictures. If super-resolution is authorised, amend the specification to define the exception, permitted source material and acceptance criteria. The documentation checkbox currently passes even if the required model provenance, licence, digest and recipe are absent.

2. **P1.** An interrupted regeneration can leave a mixture of old and new files. Path: A disk fills or the process is killed while replacing the 50 cuts and manifest. Evidence: traced `TODO-01-wallpapers.md:163,168` and `tools/cuts.py:176-199`. The existing writer replaces individual cuts before publishing the manifest. `tests/test_wallpapers.py:202-213` explicitly accepts this intermediate state and relies on another run. Specify recoverable publication of the complete generation, including the masters, cuts and associated metadata. Test interruption and disk exhaustion at publication boundaries, verify the previous generation remains usable and verify successful retry.

3. **P1.** The 4K acceptance checkpoint can pass ordinary enlargement or fabricated detail. Path: A model produces interpolation, sharpening halos, grain or compression noise while preserving the downscaled composition. Evidence: traced `TODO-01-wallpapers.md:167,170,172-174,181`. The required enlarged control passes `--same`, and the checkpoint requires only its successful exit. Define reproducible per-picture detail comparisons against an equivalent encoded enlargement, meaningful acceptance thresholds and full-resolution visual acceptance for genuine improvement without artifacts. Exercise a deficient candidate that passes composition comparison but fails the final acceptance check for insufficient or spurious detail.

4. **P1.** The checkpoint does not require the regenerated originals to pass desktop quality checks. Path: New fine structure introduces banding, seams or unreadable icon backgrounds while the reduced picture still matches its predecessor. Evidence: traced `TODO-01-wallpapers.md:168,181`, `docs/quality.md:6-13` and `tools/views.py:251-267`. Require `--write` followed by `--check`, read back the measured manifest labels and generated quality table, and inspect all ten originals at full resolution for edge defects and artifacts. Prove a planted defect fails the final verification.

5. **P1.** The retained 2560 x 1440 size remains optional and unprotected. Path: A future regeneration omits the new cut or changes its dimensions, breaking an importer that needs the former master size. Evidence: traced `TODO-01-wallpapers.md:154,177`, `tools/cuts.py:29,57-64,149-170` and `docs/sizes.md:5-9`. Define the stable cut identifier, path and exact dimensions. Require it in manifest validation and test the actual files, dimensions, digests and source relationships for both lights of all five designs. Reject a missing or incorrectly sized compatibility cut.

6. **P1.** The proposed JPEG refusal guarantee has no implementing step or adequate proof. Path: A truncated model output, damaged repository picture or oversized historical JPEG reaches the comparison or diagnostic command. Evidence: traced `TODO-01-wallpapers.md:163,170-171`, `tools/cuts.py:78-90,161` and `tools/views.py:151-160,244-245`. The existing decoder checks side length before conversion but discovers some corruption during decoding, and the manifest checker reads entire files into memory. Define enforceable encoded-size, dimension and decoding limits for both current and historical inputs. Specify how corruption requiring decoding is detected, and test refusal without uncontrolled allocation, traceback or partial output.

7. **P2.** Historical comparison conflicts with the new minimum size and the migration order. Path: The builder compares a newly generated pair against `HEAD` before renewing its manifest, then compares the completed set against `v1.0.0` after raising the minimum. Evidence: traced `TODO-01-wallpapers.md:167-170,176,181`, `tools/views.py:151-160` and `tools/cuts.py:57,179-185`. I verified `git show v1.0.0:manifest.json` declares 2560 x 1440. Define separate historical validation that accepts legitimate older dimensions, specify how staged candidates are compared before publication, and test default `HEAD`, explicit historical references, missing pictures and unrelated or invalid revisions. The mirror test must refresh candidate metadata so a digest mismatch cannot masquerade as a successful composition refusal.

8. **P2.** Existing browser and integration tests will reject the requested result. Path: The normal website and repository suites run against the ten 4K masters and fifth cut. Evidence: traced `tools/browser/product.mjs:46,172`, `tests/test_wallpapers.py:138,212,243-247` and `tests/test_views.py:432-437`. The tests require a 2560-pixel fullscreen image, 40 download links, 50 files and rejection of a cut equal to the new master dimensions. Update the fixtures and assertions to cover 3840 x 2160 fullscreen rendering, 50 accessible downloads, 60 files, genuinely oversized cuts and the new minimum. Verify scripted and script-free downloads against their actual digests.

9. **P2.** Fault extraction lacks complete command and recovery semantics. Path: A maintainer requests crops from a clean run, several simultaneous faults, or explicit `--surface` files, or encounters an unwritable or full destination. Evidence: traced `TODO-01-wallpapers.md:171` and `tools/views.py:235-252`. Specify valid option combinations, clean-run output, preservation of failing diagnostic exit status, unique filenames for multiple faults, and publication only after every crop succeeds. Test each command independently, including edge coordinates, multiple faults, destination failure and retry. Finding one planted fault inside a crop does not prove the complete fault set was exported.

10. **P2.** The importer notification precedes the commit it must identify. Path: The builder follows the checkboxes in order and sends requests before the new files have an immutable, fetchable revision. Evidence: traced `TODO-01-wallpapers.md:178-179,325-340` and `AGENTS.md:16`. Move notification after verification, commit and push. Identify the authoritative recipient list, include the new compatibility paths and matching digests, and record successful request numbers with retry handling for failed recipients. Keep adoption confirmation in §11.

11. **P2.** The operator's required visual delivery is missing. Path: Each upgraded pair is completed and committed without appearing on the operator's progress page. Evidence: traced `TODO-01-wallpapers.md:172-179` against `AGENTS.md:17`. Add the required lookup and republication of the existing private progress page after each finished pair, with large day and night images and the corresponding commit. Verify the published result.

12. **P2.** The generated README can continue advertising the old resolution. Path: The masters and manifest change while readers still see 2560 x 1440 in the repository badge and description. Evidence: traced `TODO-01-wallpapers.md:175-177`, `README.md:19,42` and `tools/readme.py:11-20`. Regenerate and check the README from the new manifest, verify the sizes guide and built website, and distinguish the historical release archive from the current 4K download.

13. **P3.** The closest Linux alternative offers a useful benchmark for inspection. [Upscayl](https://github.com/upscayl/upscayl) is the strongest direct alternative for this enlargement job. At `TODO-01-wallpapers.md:170-174`, add a single batch comparison command producing aligned full-resolution crops of the previous image, ordinary enlargement and proposed replacement, with a concise per-picture verdict and the worst locations. This would make the existing manual comparison faster and easier to repeat without introducing another user interface.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention
