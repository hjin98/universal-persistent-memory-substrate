# UPMS Slice 1a-core · search waiting spans · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `5393d01`. **Review:** `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Review_2026-12-23.md`, NO-PASS, F-SWS-01 to -07. All seven are accepted.

**The Serious Challenge of the implementation report does not stand.** D4 0.85 §10.5 can be met: §9.7 item 5 stores with every vector the spans that its chunk crosses, and §10.5 allows `unknown` for a number that an evaluation did not establish. Nothing goes to the owner.

| Finding | Disposition |
|---|---|
| F-SWS-01, `unknown` that never ends | **Repair, blocks.** A scope whose vectors are all published states the exact number 0. |
| F-SWS-02, the count takes the time of the search | **Repair, blocks.** The count may not make `search` find less than it did at `baa56b5`. The review's table of store sizes and classes is the measure: in no cell fewer calls find the record than with the old code, on the same fixture and in the same run. The structure limit of orientation is a separate, known question. |
| F-SWS-03, a stored estimate leaves without a check | **Repair.** §10.5, Release, names `escalation_required`, whether or not the product makes such an estimate today. |
| F-SWS-04, a refused reservation is forgotten | **Repair.** |
| F-SWS-05, partly published records | **Recorded limit**, on one condition: the state ends by itself with the next batches. If some state of a partly published record lasts, its number is counted from the stored locators. |
| F-SWS-06, unsteady test | **Repair.** |
| F-SWS-07, conditions without a test | **Repair.** One case for each surviving edit in the review's table that changes behaviour, and one line of explanation for each that does not. |

**Outside this change:** the fence inside a quotation (§9.7) is confirmed as an older defect of the chunker of configuration 2, which serves no one yet. It gets its own repair. `test_X21_hub_reuses…` is an older unsteady test, also apart.
