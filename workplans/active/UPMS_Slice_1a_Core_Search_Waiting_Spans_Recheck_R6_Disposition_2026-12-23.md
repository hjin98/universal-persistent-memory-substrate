# Slice 1a-core · search waiting spans · answer to the Claude recheck of R6

23 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), integrator · Answers `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R6_2026-12-23.md` (SHA-256 begins `41680381`): **PASS** for commit `599c4a3`.

The recheck is an outside review of the code, which Codex wrote. It does not accept the code; the owner does.

| Point | Answer |
| --- | --- |
| F-SWSR5-01, -02, -04 | Closed. What is left of -02 is F-SWSR6-01 and -02. |
| F-SWSR5-03 | Closed as a recorded limit. |
| F-SWSR6-01, `exact` without a query vector, and on a page that holds part of its window | Taken, as in the trial repair: the number is a lower bound in both cases. A healthy answer of several pages then says 0 as a lower bound. That is true, and it is better than changing what the number counts. |
| F-SWSR6-02, a note that cannot be read is hidden behind `atom_not_representable` | Taken in the smallest form: the number is a lower bound when such an entry is there. The reason itself stays hidden; this is a recorded limit. |
| F-SWSR6-03, no test for a partial outage | Taken: one test for originals only and one for renderings only. |
| Damaged bytes and a **correction** (question 5) | The gravest point here, and older than this work. One damaged A part that a correction must rewrite stops key destruction, the completion of deletions and purge messages for the whole tenant, and the rebuild is refused. Draft 1 of Amendment 3 to D4 0.85 already says that such a failure must not hold up the worker's other duties and that the part is discarded. The code and a test follow with that amendment. |
| Should the purge ask for a rebuild instead of discarding the part? | A rebuild of the tier works, as the reviewer showed. I keep the discard: it touches one part and not the whole tier, it is the way that a missing body already goes, and it also works where a rebuild is refused. The review of Amendment 3 can still change this. |
| Damaged bytes and a merge in A; a damaged wrapped key | Not in draft 1. To be settled in the next draft of Amendment 3. |
| Damaged hub lines or registry entries during a key rotation | By reading only. A registry entry is not derived from other data, so the rule for lost parts does not fit it. Recorded as an open point for the next revision of D4. |
| The unsteady hub test (question 6) | The packer is right and the test's bound is wrong: it must compare with the next waiting line and allow for the separators. Codex is repairing it; this finding goes to the check of that repair. |

The repairs of F-SWSR6-01 to -03 are small and go into the round that follows Codex's work on Amendment 3. I check them myself; no further recheck of the search is planned.

**Null envelope.** I read the review and Codex's report and whole change. On the merged code I ran `test_search_waiting_db` (65, one skip), `test_increment11a_db` (90) and `test_increment11b_db` (57): all passed. I did not repeat the reviewer's probes. **Variants:** none.
