# Review: the browser check of the website

The repair of the red Site run 52140763676 and the traces of a red run, both on the way to D01 T01 §11.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T17:35:49Z
- Candidate: 0526ccf7385cc786cdb96ac42f57dd4e7c0a59c9
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 42
- Digest: 3319a6b376055d9a

## Adversarial: needs-attention

1. **P2.** Interrupted trace replacement destroys previous evidence. `.github/workflows/pages.yml:84` raises the deletion range to 99 files per browser. `tools/common/browser/check.mjs:58-60` removes existing files before copying replacements, violating the section's interruption guarantee.
   - Path: A repeated local check using `TRACES=99` is interrupted during trace publication, or the disk fills.
   - Evidence: traced. Terminate the process after the deletion loop and before `copyFileSync`. The previous traces are gone and their replacements are incomplete.

## Integration: needs-attention

2. **P1.** Multiple broken pages still share one trace. `.github/workflows/pages.yml:84` changes the retention limit, but `tools/common/browser/check.mjs:50,67-74` retains one file per browser context and reuses that context across URLs.
   - Path: A shared website change breaks seven pages at the same viewport and appearance.
   - Evidence: traced. Plant seven page-specific failures in the ordinary `look()` traversal. All seven calls to `tell()` pass the same context, and `kept.has(file)` collapses them into one trace.

3. **P2.** A genuine website failure can leave the workflow without any trace artifact. `.github/workflows/pages.yml:81-91` runs the website tests before the publication check.
   - Path: A broken image on the homepage makes the clean-site test fail.
   - Evidence: traced. `tests/browser.test.mjs:12-17,42-45` runs against a temporary copy and removes its traces during teardown. The failed step skips the publication check, and the uploader ignores the missing files.

## Source-defect: approve

## Consistency: needs-attention

4. **P2.** An unavailable measurement is still reported as a page colour defect. `tools/browser/design.mjs:30,293-299` returns `best: null` after timeout, then compares the actual CSS colour against null.
   - Path: The browser fails to paint the measurement canvas for five seconds while the displayed wallpaper and clock are correct.
   - Evidence: traced. Apply the permanent empty-draw fixture from `tests/browser.test.mjs:68-73` to the production clock check. Every affected clock receives `right: false` and produces a page fault. The checker should distinguish an unavailable measurement from an incorrect colour.

## Quality: needs-attention

5. **P2.** The seven-fault regression bypasses the behaviour it needs to prove. `tests/browser.test.mjs:48-59` creates seven separate contexts for the same URL, guaranteeing separate trace identities before the checker encounters a fault.
   - Path: The production traversal groups multiple broken URLs into one context.
   - Evidence: traced. The fixture explicitly calls `browser.newContext()` inside its loop, whereas `tools/common/browser/check.mjs:67-74` creates the context outside the page loop. The regression passes with finding 2 intact.

6. **P3.** The workflow regression reads an unscoped text match. `tests/browser.test.mjs:38` accepts the first matching `TRACES` line anywhere in the workflow. Move the setting to another step and the test continues passing while the publication check silently returns to five traces.

## Optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: findings
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

- Declined: finding 1, the traces in `build/` are of the run before and are out of date as soon as a new one ends with a fault; a run of GitHub starts with none.
- Implemented: finding 2, a trace belongs to one window and holds every page that was looked at in it, so no broken page is without one; the comment says so, and the test plants a second page in one window and finds both steps in one trace, in e510a183e2d4b6886c61e1d4d746c715e405eb4e.
- Implemented: finding 3, the website is checked before the planted faults, so a fault of its own leaves its traces, in e510a183e2d4b6886c61e1d4d746c715e405eb4e.
- Implemented: finding 4, a canvas that stays empty is a sentence of its own and says nothing about the colour, in e510a183e2d4b6886c61e1d4d746c715e405eb4e.
- Implemented: finding 5, the test has both cases now: seven windows with a trace each, and two pages in one window that share one, in e510a183e2d4b6886c61e1d4d746c715e405eb4e.
- Implemented: finding 6, the number is read from the step that checks what will be published, in e510a183e2d4b6886c61e1d4d746c715e405eb4e.

## Round 2: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T17:48:01Z
- Candidate: 9cde20a16418f3074cb8bb73d24ce6d8d09b6926
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 38
- Digest: 77a6c78c9956a814

## adversarial: needs-attention

1. **P2.** Interrupted trace replacement still destroys previous evidence. `tools/common/browser/check.mjs:58-60` deletes existing traces before copying replacements. The rationale in `docs/reviews/01-wallpapers/site-check.md:59` does not satisfy the section's interruption guarantee.
   - Path: A repeated local browser check is terminated during trace publication or runs out of disk space.
   - Evidence: traced. Interrupt `end()` after the deletion loop and before the first `copyFileSync`. The previous traces are gone.

## integration: needs-attention

2. **P1.** Seven broken pages can still produce one trace. `.github/workflows/pages.yml:81` increases the retention limit, while `tools/common/browser/check.mjs:50,67-74` deduplicates faults by browser context and reuses that context across pages.
   - Path: A website change breaks seven design pages at the same viewport and appearance.
   - Evidence: traced. Plant seven page-specific faults in the ordinary `look()` traversal. Each `tell()` supplies the same context, so `kept.has(file)` collapses all seven into one archive. This fails the explicit seven-trace acceptance criterion in `todo/01-wallpapers/TODO-01-wallpapers.md:403`.

## source-defect: approve

## consistency: approve

## quality: needs-attention

3. **P2.** The revised regression explicitly accepts the trace-sharing failure. `tests/browser.test.mjs:48-63` creates seven contexts artificially, plants an eighth fault in the first context and verifies that the eighth archive does not exist.
   - Path: The production traversal encounters multiple broken URLs in one browser context.
   - Evidence: traced. The fixture creates a context inside its loop at line 52. Production creates one outside its page loop at `tools/common/browser/check.mjs:67-74`. The regression passes while finding 2 remains reproducible.

4. **P2.** The empty-canvas regression bypasses the repaired clock classification. `tests/browser.test.mjs:68-79` exercises `ground()` alone and never invokes the changed reporting logic.
   - Path: A browser repeatedly returns an unpainted canvas during the production clock check.
   - Evidence: traced. Revert `tools/browser/design.mjs:299-300` to the previous unconditional `!s.right` check. The fixture still receives `best: null` and passes, despite the original false colour diagnosis returning.

5. **P3.** The workflow regression accepts malformed trace counts and rejects harmless formatting changes. `tests/browser.test.mjs:38` captures a numeric prefix and requires the command immediately afterward. Change the setting to `TRACES: 99oops`. The fixture receives `99`, while `tools/common/browser/check.mjs:27` converts the actual setting to `NaN` and retains no traces. Conversely, inserting a comment between the setting and command breaks the fixture despite preserving workflow behaviour.

## optimization: approve

LENS adversarial: findings
LENS integration: findings
LENS source-defect: clean
LENS consistency: clean
LENS quality: findings
LENS optimization: clean
HIGHEST: P1
OVERALL: needs-attention

- Declined: finding 1, as in round 1: these are leftovers of an earlier local run in `build/`, which the same check makes again.
- Declined: finding 2, no evidence is lost: the trace of a window holds each page that was looked at in it, and each fault is printed with its page. The item of §11 says so now in 06ee913bcecb4500ef0c73869e764bd09c8f7715, and its completion review judges it again.
- Declined: finding 3, for the same reason: the test proves both cases, seven windows and two pages in one.
- Implemented: finding 4, the judgement is a function of its own with a test that fails with the old one, in 06ee913bcecb4500ef0c73869e764bd09c8f7715.
- Implemented: finding 5, a count with anything but a comment behind it is refused, in 06ee913bcecb4500ef0c73869e764bd09c8f7715. That another form of the step makes the test fail is meant.
