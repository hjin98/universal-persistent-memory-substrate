# UPMS Slice 1a-core · search waiting spans · disposition of the Claude recheck of R3

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `ec66c94`. **Review:** `UPMS_Slice_1a_Core_Search_Waiting_Spans_Claude_Recheck_R3_2026-12-23.md`, SHA-256 `01afdda8719921a51e82143f4fee2e1e8dee98d5b4146b8618f4c36c97107756`, NO-PASS. F-SWSR2-01 to -05 are closed; -06 is a recorded limit. All five new findings are accepted.

**What the integrator ran again,** with the reviewer's cases, configuration 1: both forms of the stuck rebuild and the stuck purge, on R3 (each ends with one note that waits for ever, no work offered) and on the reviewer's trial repair (each ends at 0); 46 unreadable parts on R3 (recall gives no page) and on the trial repair (5 items, one entry); 201 unreadable parts on R3 (no page in any class).

| Finding | Disposition |
|---|---|
| F-SWSR3-01, spans of a dropped part are never offered for work | **Repair, blocks.** D4 §9.3 and §9.5: what waits must be offered until it is embedded or has failed for good. When a published A part is dropped and its spans are not in what replaces it, the next append must look for them. Clearing the recorded seek point of the parts that stay is one way. |
| F-SWSR3-02, many unreadable parts leave no room for results | **Repair, blocks.** D4 §§9.3, 10.3 and 10.10. The text asks that what was not evaluated is reported; it does not ask for one entry per part. One entry for each scope, kind of part and reason, **with the number of parts**, reports it in full. |
| F-SWSR3-03, a healthy vector is dropped with a damaged record's tail | **Repair if it is a small change;** otherwise a recorded limit. It needs damage and a lasting failure together, and the count is honest. |
| F-SWSR3-04, guards without a test | **Repair.** First q07: the purge of a damaged published part drops the tails that depend on it. For each of the other 11 edits: a test, or a reason why it changes nothing or is caught by a module that the reviewer did not run. |
| F-SWSR3-05, recorded limits | Append stops while a part is damaged: a limit; the rebuild that repairs it is offered. Two `work_budget` entries: the grouping of F-SWSR3-02 removes them. A body that does not authenticate starts no rebuild: a limit, as before. |

**Added by the integrator, by reading, not run (F-SWSR3-06).** The exact routes build their entries the same way: `_skipped` in `search.py` writes one for each E1 or E2 part, for each member of the plan and for each block. Many E1 or E2 parts that cannot be read, or that a budget stop leaves out, may then fill the page too. This was so before R3. The next round tests it with many parts. If a page is lost, it takes the same repair; the number of spans must not be counted twice.

**Not accepted yet.** Search R3 is not offered to the owner. The next round is limited to these findings.
