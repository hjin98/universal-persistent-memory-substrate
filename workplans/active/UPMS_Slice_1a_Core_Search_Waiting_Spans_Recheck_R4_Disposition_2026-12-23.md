# UPMS Slice 1a-core · search waiting spans · disposition of the Claude recheck of R4

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `6395c67`. **Review:** `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R4_2026-12-23.md`, SHA-256 `9c08460d6afb7394bd7b46f8f5f447866cb785f394306ea8a841ab5c3ce56c97`, NO-PASS for one finding. F-SWSR3-01 is closed for tier A only; -02, -04 and -06 are closed; -03 and the rest of -05 are recorded limits. All five new findings are accepted.

**What the integrator ran again,** with the reviewer's cases for F-SWSR4-01: a single lost body, and empty serving tables, each for E1 and E2. All four fail on the code of `6395c67`: after the purge no work is offered and the healthy notes stay waiting; in the second E2 form the search by issue number does not find the note. All four pass on the reviewer's trial repair. The integrator also read the branch in `purge.py`: it retires the part and moves no seek point. The other findings were not run again.

**A correction.** The report of R4 says that the loss paths that retire live parts without replacement use the rewind, and the integrator committed R4 with that statement. It is true for A only.

| Finding | Disposition |
|---|---|
| F-SWSR4-01, notes of a dropped E1 or E2 part are never offered for work | **Repair, blocks.** D4 §9.3 and §9.5 hold for every tier. After any loss of a published part, in any tier, the next append must look again from the first lost position. One rule for all three tiers is preferred to a second copy. |
| F-SWSR4-02, two coverage numbers can be wrong | **Repair.** `unavailable_parts` is marked `exact` and must count each part once. `evaluated` may not state a lower bound above the truth: a route that did not run evaluated nothing. If the true number is not known, say so. |
| F-SWSR4-03, `parts` is missing instead of `null` | **Repair,** in every place that writes skipped entries (D4 §10.5). |
| F-SWSR4-04, rules without a test | **Repair.** First the three edits to where the rewind goes; the loss tests must look for the first note of the lost part, not only the last. Then the nine edits to counts and names: a test, or a reason why the edit changes nothing. |
| F-SWSR4-05, cost of a rewound probe | **Recorded limit.** 0.5 s at 60,000 spans in the reviewer's run; one to three seconds at 120,000 is an estimate. It is paid only after a loss, until the next note is published. |
| F-SWSR4-05, room on the page | **Recorded limit.** Many scopes, each with an unreadable note, and many alternatives together can leave no page in recall. The number of entries in that case is as before R4. |

The reviewer's note on F-SWSR3-03 is taken into the limit as the owner will read it: the exact search still finds the note, the answer counts it as waiting for search by meaning, and one append restores it once the failure ends.

**Not accepted yet.** Search R4 is not offered to the owner. The next round, R5, is limited to these findings. It starts from the code of the chunker follow-up, because both change `index_jobs.py`, `search.py` and `tests/review_mutants.py`.
