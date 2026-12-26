# Release 1.1.0

The sources of the release: version, notes, banner of Impossible Brand, pictures of the website, the site kit of Impossible Icons 580fdb1 (copied, owned there) and the test of a repair.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T01:28:09Z
- Candidate: f5bebf7c9abe6d95297c06b704723ff749717b79
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 40
- Digest: 920d67e451d28a79

## Adversarial: needs-attention

1. **P2.** Rollback can leave a repair partially applied when the disk remains full. `tools/common/drift.py:359` restores the previous file through `save()`, which allocates another temporary file before replacing the repaired one.
   - Path: A Linux repair replaces the first file successfully, then exhausts available disk space writing the second.
   - Evidence: traced through `tools/common/shell.py:224-234` and `tools/common/drift.py:259-261,359-361,477-480`. Keep returning `ENOSPC` during restoration. The first replacement remains on disk while the report returns `repaired=[]`.

2. **P2.** The path-length check accepts destinations Linux cannot write. `tools/common/drift.py:148` measures the upstream relative path without accounting for the destination checkout prefix or terminating null byte.
   - Path: An external repository supplies a deeply nested file under the copied `tools/common` directory configured at `family.json:221`.
   - Evidence: ran a read-only Python probe against `drift.tree()` with `tools/common/` followed by sixteen 240-character directory names and a 226-character filename. The validator accepted the 4,095-byte relative path. `os.stat()` on the resulting 4,135-byte destination returned `Errno 36 File name too long`.

## Integration: needs-attention

3. **P3.** The repair test exercises a different application mechanism from production. `tests/test_views.py:515` runs `git apply` against the working tree. `.github/workflows/drift.yml:89-91` applies the patch exclusively to the index and validates its raw staged changes through `repairs.py`. Reproduce by making the validator reject one of the two repaired paths. This test still passes while the workflow refuses the repair.

## Source-defect: approve

No findings.

## Consistency: approve

No findings.

## Quality: needs-attention

4. **P2.** The full-disk regression test assumes disk space immediately becomes available again. `tools/common/test_common.py:529-536` raises `ENOSPC` only on the second save, allowing the rollback save to succeed automatically.
   - Path: A genuinely full filesystem remains full during the immediate rollback attempt.
   - Evidence: traced through the mock at `tools/common/test_common.py:531-533`. Change its condition to `len(calls) >= 2` to reproduce the persistent failure. The original-content assertion then fails because the rollback cannot restore the first file.

## Optimization: approve

No findings.

LENS adversarial: findings  
LENS integration: findings  
LENS source-defect: clean  
LENS consistency: clean  
LENS quality: findings  
LENS optimization: clean  
HIGHEST: P2  
OVERALL: needs-attention

- Filed: Impossible Icons 1798248768297701-378148 (findings 1, 2 and 4) because `tools/common` is its kit, and the copy here stays equal to it
- Implemented: finding 3, the test puts the repair into the index alone and asks repairs.py before it commits, in 7c8c406 at tests/test_views.py:516; it fails when repairs.py refuses one of the two files, tests.test_views.Written.test_the_patch_of_a_repair_carries_both_files -> OK

The findings touch no file that is in the archives, so v1.1.0 is f5bebf7, the reviewed commit.
