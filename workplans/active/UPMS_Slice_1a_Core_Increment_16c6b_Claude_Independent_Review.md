# Review of increment 16c-6b

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI).
- **Subject:** branch `upms-increment-16c6b` at `93f1aa8b968b531eef77669f4f33b4cc9d0d110b`, against `551e9d0`, `src` only. Protocol: SSDP 7.2.1.
- **Authority:** D4 0.77 sections 8.3, 9.3, 9.4, 12.3, 14.1 and 14.6 (relevant passages); evidence 1.79 ML-1, Q4-5, BK-3 and CH-3.
- **Verdict: NO-PASS.** One finding blocks the branch (F-16C6B-01). One blocks its merge with 16c-6c (F-16C6B-02). Both repairs are small.

## Blocking findings

### F-16C6B-01 (Medium, data): after the upgrade, a deleted rendering's vector can stay on disk while the deletion reports complete

- **Where:** `src/upms/db/migrations/0036_analysis_generation.sql:20-23`.
- **Cause:** a version 2 vector segment can hold part of a rendering. Only its `continuation` field then names the rendering. The migration clears that field. Deletion and correction use it to find the segments to rewrite (`deletion.py:526`, `similarity.py:259`), so they miss this segment.
- **Reproduction:** `rt_win.py`, `Windows.test_legacy_chunks` and `test_legacy_partial`. Build part of a rendering, put the segment in the predecessor's form, run the migration's own UPDATE, delete the rendering and finish the purge. Surface A reports `complete`, and vector 0 of the rendering can still be decrypted from the segment. Without the UPDATE (`test_new_partial`) it is gone.
- **Reach:** upgraded instances with a partly embedded version 2 rendering, until that segment is merged or rebuilt. No query serves the vector.
- **Broken rule:** D4 9.4 (a deletion, correction or redaction purges the rendering's vector); CH-3.
- **Smallest repair (not run):** in the migration, queue these segments in `serving.a_cleanup` and `serving.a_rewrite` before clearing the field. Or keep the field, and let `IndexJobs.begin` ignore it as a resume point when the segment has `windowed_renderings = false`. Add the case as a test.

### F-16C6B-02 (High, authority; at the merge with 16c-6c): the merge does not keep the two read rules alike

- **Where:** `src/upms/authz.py:488` and the loop after it (`readable_revisions`).
- **Cause:** 16c-6c makes a malformed permission row deny everything, own records included. It changes `_scope_evaluation` only. The set-based read loads the entries itself. Git merges the two files without a conflict.
- **Reproduction:** `rt_elig.py`, `Diff.test_merged_malformed`, on the merged file. The set-based read admitted 3,921 (caller, record) pairs that the scalar rule denies. Example: a row holding only `{"who": "other", "rights": "r---"}`.
- **Limit of this evidence:** the comparison is between the two functions. No search answer exposing such a record was produced; the scope check and the final release check may still stop it.
- **Broken rule:** D4 7.1 (unknown permission state denies).
- **Smallest repair (run):** in the merge, after the row is unpacked, add `if not valid_permission_entries(entries): entries = None`. With it: no extra and no missing record in 960 calls (40 populations).

On its own, the subject agrees with its own scalar rule.

## Recorded limits (do not block)

- **L1 (Medium): a second restore strands deferred detection.** `deferred_language.py:33` and `:60` need the span's restore to be the latest reviewed one. Spans still waiting when a later restore is reviewed stay `und`. Shown with an inserted later review row, not with a real second restore. Repair: accept any deferred span once the latest review approves the binding.
- **L2 (Low): a redaction drops the deferral.** `lifecycle.py:543` (`_copy_spans`) does not copy `language_deferred`. The redacted revision stays `und` after the review. Reproduced. An owner can correct the tag.
- **L3 (Low): an unreadable payload is retried every 30 s without end.** Each try adds two processing records and a manifest. Read in the code, not run.
- **L4 (Low): one malformed permission row can make the whole set-based read raise** where the scalar rule still answers for other records. It fails closed. The repair of F-16C6B-02 removes it.
- **L5: after a restore from an archive older than the detection**, replay keeps the corrected tag and its generation, but not the detected tag and confidence that history shows. This is Sol's own open authority question. It is not settled here.
- **L6: a correction to plain `zh` on a span with script `Zyyy`** uses the fallback analysis. `zh-Hans` works. Read in the code.

## What was judged

1. **Eligibility.** The random comparison covered 150 populations of 60 records each, with well-formed permission rows: 3,600 calls, 10,942 readable and 208,658 unreadable answers, **no difference**. With malformed rows: 2,828 calls answered, no difference; 772 calls raised. The populations mixed scopes, tenants, owners, session grants, ended sessions, containment, reviews, tags, archive state, suppression, corrections, redactions, deletions, missing and cyclic links, deep chains and wide link lists.
2. **Analysis generations.** 12 random histories of 28 steps each mixed corrections with appends, merges, staged rebuilds, corrections during a build, and purges. After each step every span was in exactly one segment or in the delta, matches equaled a direct analysis of the text, and term statistics equaled those from the text alone. No failure in 336 checks.
3. **Corrections and detection.** A later detection did not replace a correction. Sol's replay test gave the same final tag and generation. A correction that races a detection is refused and voided in the log (read, not run).
4. **Rendering windows.** On a new segment, a deletion removed every window, from answers at once and from disk after the purge. F-16C6B-01 is the exception.

## What ran and what did not

- **Ran:** `rt_elig.py`, `rt_elig2.py`, `rt_gen.py` and `rt_win.py` over PostgreSQL on loopback TCP, one process at a time; Sol's `tests.test_increment16c6b_db` (10 tests, pass). Early harness errors were in the reviewer's own scripts and were corrected.
- **Did not run:** the rest of the regression suite, Sol's mutants and timings, a real second restore, a process crash in the middle of a build, a key-service outage, the full merged tree, and a search over windows of a suppressed, corrected or redacted rendering.
- **Variants:** three versions of the eligibility code (subject; merged; merged and repaired). Well-formed and malformed rows were both used for the first two. No variant was selected for performance.
- **D1/D2 tensions:** none searched. No judgment here relies on D1 or D2.
