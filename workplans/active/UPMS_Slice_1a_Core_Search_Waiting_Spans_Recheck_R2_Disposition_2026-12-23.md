# UPMS Slice 1a-core · search waiting spans · disposition of the Claude recheck of R2

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `968aa76`. **Review:** `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R2_2026-12-23.md`, SHA-256 `ffbfc3b3405c259d8be8375020672dc4ad5e5f4c2afc07e5db4b02ce40355d16`, NO-PASS. F-SWSR1-01, -03, -04 and -05 are closed; -02 stays open. All six new findings are accepted. The integrator confirmed the causes of the three blocking ones by reading the code and did not run them again.

| Finding | Disposition |
|---|---|
| F-SWSR2-01, a purge during a rebuild loses a record's first vectors | **Repair, blocks.** D4 §9.5: a set of parts replaces the old one only when it holds every chunk of each record it claims. The repair makes that true after a purge too. |
| F-SWSR2-02, a kept old part hides new vectors | **Repair, blocks.** D4 §10.3 step 4 compares every vector of eligible spans' chunks in the published parts. Search therefore reads every part that holds one, whichever part marks the record. |
| F-SWSR2-03, a damaged old part is kept and the rebuild repeats | **Repair, blocks.** A part without a body or a live key serves nothing and is not kept. The parts that stay do not claim a record of which a part is gone: it counts as waiting. |
| F-SWSR2-04, a second build is not charged | **Repair.** Small, and in code this change made. No estimator is bound, so nothing in service is affected. |
| F-SWSR2-05, conditions without a test | **Repair** for k01, k06, k08, k11, k12, k13 and k15. The random histories of the rebuild get purge steps that run to their end. |
| F-SWSR2-06, cost | The check that is made twice in one transaction: remove one, if the other covers it. The duplicate vector after a merge: keep one if that is a small change; otherwise it stays a recorded limit. The time at 120,000 spans is a recorded limit. |

**Common cause.** Coverage is decided per span, but parts are kept, dropped and read whole. All three blocking findings come from that. The next round looks for one rule that says when a set of parts holds a record completely, and uses it for publishing, keeping and counting.
