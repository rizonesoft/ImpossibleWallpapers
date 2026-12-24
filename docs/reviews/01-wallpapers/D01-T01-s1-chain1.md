# D01 T01 §1: Outside review of the first version

## Plan self-check:

1. Each `Done when:` can fail: the browser check exits non-zero on a fault, the record must hold a verdict for each finding, and each new test is run once without its repair, where it has to fail.
2. The section writes no new tool. Refusals it repairs (a broken manifest, a picture that is no JPEG, a full disk) are in the threat model and get tests; the planted red commit is taken back with `git revert` at once, never with a force-push.
3. The one contradiction found was the owner of `tools/common/`: a repair made here is undone by the next look of `drift.yml`. The section now sends those to Impossible Icons.
4. The flags of `tools/common/browser/check.mjs` (`--every`, `--pictures`), `tools/drift.py` (`--repair`, `--built`, `--live-only`) and `helio ask` were read in their source or help on 2026-12-24.
5. Paths and sizes were read at aa0d3fb: `tools/drift.py` 8 lines, `tools/readme.py` 22, `tools/common/drift.py` 246. `docs/reviews/` did not exist and is made here.
6. Nothing changes a format: `manifest.json`, the addresses of the website and the names of the files stay, because Impossible OS and Impossible Fonts read them.
7. Malformed input is in the threat model: a broken manifest, a wrong picture, answers of GitHub that are not whole.
8. One writer at a time is the model. `drift.yml` pushes to `main` too, never forced, and every push here follows `git pull --rebase origin main`.
9. Only Linux runs these tools (WSL and GitHub's runner); the website is tested in three browsers by `pages.yml`.
10. `tools/common/shell.py` checks each path with `inside()`; the repository holds no links, and the threat model says so.
11. Each item has one action, a path in backticks, a `Done when:` and a cheaper substitute.
12. A request to Impossible Icons that is not answered does not hold the section: a section made with `add-todo` holds it. A failed download in `drift.py` writes nothing, which its test proves.
13. The threat model names platform and interpreter, writers and kills, links, and input from outside and from inside.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-24T19:48:21Z
- Candidate: 7706c8bc2d76a877d4a30fe09356c3deafbf878c
- Effort: medium
- Lenses: plan
- Lines: 30
- Digest: 6b91b1df5efe5074

1. **P1.** The drift checkpoint can pass without checking the live website or reaching its sources (§1 lines 73, 80). Path: A maintainer runs the prescribed checkpoint against a stale deployment or during a GitHub outage. Evidence: traced `tools/common/drift.py:238,246` excludes live checks without `--built` and allows unreachable sources to return success outside live-only mode. Require a fresh build, an explicit live comparison, and recorded results distinguishing agreement from unavailable evidence. Exercise all three copy rows, family membership, About metadata and links in `family.json:182-257`, including their repair and refusal behaviour.

2. **P1.** Interrupted writes and full disks have no acceptance proof (§1 lines 60, 67, 74-75, 80). Path: A scheduled family repair runs out of space or a site build is killed during replacement. Evidence: traced `tools/common/drift.py:194,244` writes directly to the destination, and `tools/common/shell.py:197-204` moves the old site before installing its replacement. Require interruption, refused-write and disk-full tests at the affected write boundaries, verifying original bytes, failure reporting and successful recovery on rerun. Blocking shared defects need an adopted, tested owner repair before claiming this guarantee.

3. **P1.** The picture refusal contract has no negative test for invalid input (§1 lines 60, 73-74, 80). Path: A contributor supplies a malformed manifest, an incorrectly exported master or a truncated JPEG. Evidence: traced `tools/cuts.py:23-30,43-47,77-93` reads JPEG dimensions without proving decodability, accepts other Pillow-readable formats during cutting and accesses manifest fields without a controlled refusal. `tools/website.py:24-35` checks digests without establishing JPEG validity. Require malformed JSON, missing fields, wrong formats and truncated-image fixtures through check, write and build commands. Verify named diagnostics, nonzero exits, no traceback and preservation of existing output.

4. **P1.** The proposed deployment experiment deliberately breaks the shared main branch (§1 line 76). Path: The reviewer pushes a failing test while another maintainer or automated repair advances main, or the reviewer is interrupted before reverting. Evidence: traced `.github/workflows/tests.yml:3-11` and `.github/workflows/pages.yml:26-47` show that a newer commit independently suppresses publication. A skipped build alone therefore cannot prove the failing test caused the refusal. Replace the live failure with an isolated repository exercising the same workflows or existing matching historical evidence. Bind the failed test, skipped eligibility job, unchanged deployment and subsequent successful publication to their exact commits.

5. **P1.** Image loading and failed selection recovery are untested (§1 line 72). Path: A visitor switches designs quickly or one image fails to decode on a slow connection. Evidence: traced `site/walls.js:8-15` updates the selection and downloads before decoding, then installs both images even after a rejected decode. `design/SPEC.md:16` requires the previous pictures to remain until replacements are drawable. Require delayed, failed and out-of-order responses, coherent selection and download state, preservation of the last usable pair, and successful retry.

6. **P2.** The proposed threat model omits the website's supported execution environments and external browser inputs (§1 line 60). Path: Visitors use touch devices, Firefox or WebKit, follow shared fragment URLs, or encounter unavailable browser storage. Evidence: traced `.github/workflows/pages.yml:63-66`, `design/SPEC.md:15-18` and `site/walls.js:32-33`. Extend the model to the three supported browser engines, keyboard and touch, untrusted addresses, image failures and unavailable storage. Retain Linux and Python as the tooling scope.

7. **P2.** The visual check lacks a build prerequisite and complete browser coverage (§1 lines 71, 80). Path: A reviewer starts from a clean clone or reuses an earlier build after repairs. Evidence: traced `tools/common/browser/check.mjs:11-16` reads an existing `site.json` and defaults to Chromium. `.github/workflows/pages.yml:60-66` supplies the missing build and browser installation steps. Require a fresh candidate build, installed dependencies, the three-engine check and refreshed screenshots after repairs. Run full checks through Bosun with the repository's worker limit.

8. **P2.** Shared navigation, theme persistence and accessibility escape the interaction review (§1 lines 71-72). Path: A phone visitor opens the menu, changes theme, navigates to a guide and reloads, or uses the website with scripts disabled. Evidence: traced `tools/common/site/frame.js:1-8`, `tools/common/site/page.html:23` and `design/SPEC.md:7-18`. The checklist confines interaction testing to `walls.js`. Add menu expansion and collapse, theme reversal and read-back, storage refusal, touch operation, accessible names, keyboard focus and complete script-disabled picture and download access.

9. **P2.** Download and fullscreen proof stops before the user receives the promised result (§1 line 72). Path: A visitor downloads a particular size, takes the archive or opens an individual day or night picture. Evidence: traced `tools/browser/product.mjs:7-23` checks a fragment link and one fullscreen width, while `tools/website.py:38,56-60` generates the archive, size links and individual preview buttons. Verify downloaded bytes against the manifest, archive membership and licence, both fullscreen modes, individual preview buttons, Escape, focus restoration and fullscreen refusal fallback.

10. **P2.** The review record can pass with missing coverage or unresolved blocking shared defects (§1 lines 62, 66-70, 74-75, 80). Path: The reviewer returns no findings after reading only part of the requested scope, or Impossible Icons has yet to answer a blocking repair request. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:53,62,66-75` permits an empty finding inventory and deferral of any unanswered shared defect despite promising repairs before dependent work. Require candidate-bound reviewer receipts, explicit coverage including the guides and browser harness, recorded clean results, and separate verified repairs from outstanding owner requests. A request alone cannot prove restored behaviour.

11. **P2.** Historical drift evidence cannot establish that the reviewed workflow still repairs and publishes correctly (§1 line 77). Path: A workflow or shared-tool repair changes the behaviour after run 51646317915. Evidence: traced `.github/workflows/drift.yml:38-59,93-130,132-152` separates repair, testing, landing, publication and issue handling. Require evidence that the historical run exercised the same relevant implementation, or repeat the affected proof in isolation. Include failed repair, outstanding issue creation, recovery and closure.

12. **P2.** The test checkpoint permits regression tests that fail for the wrong reason (§1 lines 67, 74, 80). Path: Reverting a production change breaks an import or fixture before the assertion runs. Evidence: traced `todo/01-wallpapers/TODO-01-wallpapers.md:74,80` requires failure without identifying its cause and restricts repairs to two Python test files. Require the expected failing assertion and subsequent passing result. Allow browser regressions in `tools/browser/product.mjs` and workflow regressions at their actual execution layer.

13. **P3.** The review lacks a reproducible browser failure record (§1 lines 62, 71-72). Playwright Trace Viewer is the strongest alternative for this review task. Beat its manual investigation steps by recording the exact candidate, page, viewport, theme, engine, failing action and linked screenshot or trace together for each browser finding, with a direct reproduction command.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention
