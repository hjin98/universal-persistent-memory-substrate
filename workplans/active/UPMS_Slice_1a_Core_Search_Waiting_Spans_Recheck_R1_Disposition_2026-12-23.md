# UPMS Slice 1a-core · search waiting spans · disposition of the Claude recheck of R1

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `8d7543a`. **Review:** `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R1_2026-12-23.md`, SHA-256 `62cf982975c15b1a6c4dba6424f790dc7a143b1b7e2cf77f51831b0320b9f9ef`, NO-PASS. F-SWS-01 to -07 are closed. All five new findings are accepted.

| Finding | Disposition |
|---|---|
| F-SWSR1-01, known numbers stated as `unknown` | **Repair, blocks.** The coverage of every span is in memory when the routes end. The indexing number, and the embedding number of every record that is not partly published, are stated exactly whatever time the routes used (D4 §10.5). Only reading stored locators may stop for time. The first disposition's measure for finding records stays. |
| F-SWSR1-02, a rebuild can lose vectors for good | **Repair, blocks the merged full suite.** It is older than this change and does not count against it. The integrator reproduced it on `8d7543a` in configurations 1 and 2: 3 of 6 vectors lost, the answer says 0, `exact`, and a further append finds nothing to do. D4 §9.5 rules it: the old segments serve until the new set covers the population. The original text is not touched, and a later full rebuild restores the vectors. E1 and E2 share the code and must be tested too. |
| F-SWSR1-03, a fresh estimate that fits is refused | **Repair.** No estimator is bound yet, so nothing in service is affected. It is cheaper to repair now than to carry as a condition. |
| F-SWSR1-04, the locator loop ignores the deadline | **Repair.** Configuration 2 only. |
| F-SWSR1-05, conditions without a test | **Repair** for n11, n12, n15, n17 to n20, and for the behaviours that only the reviewer's histories hold (n03, n04, n08 to n10, n13, n21, n26). n05 and n07: remove the code, or show a case that needs it. n02, n14 and n25: show a case, or say which earlier filter makes the edit harmless. |

**Seen before and not told.** The implementation report's table of store sizes gave found records and times, but not that the numbers were `unknown` in those cells. The next report states the status of both numbers in every timed cell.
