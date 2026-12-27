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
