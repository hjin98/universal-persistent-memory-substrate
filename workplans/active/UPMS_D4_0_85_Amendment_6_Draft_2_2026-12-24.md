# D4 0.85 · Amendment 6, draft 2: open readings of the test cases, and the size of a sent answer

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with much of the wording taken from Codex's review · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces draft 1 (`UPMS_D4_0_85_Amendment_6_Draft_1_2026-12-24.md`), whose review is `UPMS_D4_0_85_Amendment_6_Sol_Review_2026-12-24.md`. The longer analysis is `UPMS_Increment_16c_Readings_For_The_Owner_Draft_1_2026-12-24.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§5.1, 5.2, 10.8, 10.10, 11.1 and 13.2;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), T55, BK-2, W-23, V-3, V-60, CM-1, CM-6, Q4-1 and Q4-5, with the rows of Appendix B that name them (C-13.2-11 among them).

Both are in force by D-209, with Amendments 1 to 5 (D-210 to D-212, D-214, D-215).

## Why

Seventeen cases count as passed only under a reading that an implementer chose. Some are answered by ratified text, some only need their text to be followed (last table), and some need a sentence in the contract or a repair of the case (points 1 to 6 and 8). Point 7 repairs a contradiction inside D4. The grounds are the accepted texts, not what the product does.

## Text

**1. Reads whose content limit no text names (T17, CM-1).** D4 §10.10, "a key offer and a preview count as recall" becomes:

> a key offer, a preview, `expand`, `get_evidence`, `get_history` and `deletion_status` count as recall

*Why:* D4 names a class for the two nearest relatives and is silent on these four. The smaller limit protects the reader's context. Continuation is subject to §10.10's recovery and page limits.

**2. The layer of an answer (CM-1, CM-6).** D4 §10.8, "the envelope states the layer served" becomes:

> a read that releases a layer states it in the envelope as this section maps it, a `search` page with structure only included. An answer that is the envelope alone, and an operation outside the layer table, states `detail: null`

CM-1 and CM-6 follow. CM-6 runs its mappings with data that fit and an ample allowance, and then repeats them at a task allowance of zero, where the answer is the envelope alone with `detail: null`. Mutants: `null` on every page; the requested layer stated on a refusal.

*Why:* where nothing is served there is no layer to name, and a named one could suggest that content was sent. This qualifies a ratified sentence.

**3. Unknown event time, and "recent" (V-3).** D4 §§5.1 and 5.2 add:

> `observed_at` is required and may be null. It is null if and only if the precision is `unknown`; no value stands in for an unknown time.

In D4 §11.1, "recent events with attribution" gains:

> An event is recent at the projection cut if its commit time is not earlier than 168 hours before the time of the cut. Its observed time and precision are shown under the existing rules of attribution, null and `unknown` included.

V-3 reads both fields, keeps the filter on October, and checks membership in the overview at the cutoff and just before it, with old, unknown and future observed times.

*Why:* any stored value would invent a time. If "recent" followed the observed time, an event with an unknown or old time would never appear (F-16C8A-02). The seven days are those of the overlay in §11.1; their use for events is a new choice.

**4. A query in two languages (W-23).** The change cell reads:

> X16 with the real splitter and analyzer: index a zh-Hans record "部署", an en record "deployment" and a mixed record. The query "部署 deployment" generates the analyses of both languages and their lexical routes, with no exact hit on these records. The same in reverse order. With "部署" and the alternative "deployment", both single-language records are in the exact results. Similarity proposals are checked separately. The fixtures are indexed and eligible and the plan is not cut. Mutants: only the first language of each text is analyzed; the words of one text are matched across spans.

*Why:* the case contradicts D4 §10.3: the words of a text "must all occur in one span". That rule is the later and explicit one (D-205).

*Known limit:* text is divided where the script changes. A note that reads exactly "部署 deployment" is therefore no exact match for that query. The mixed-language evaluation of D2 §10 can measure the loss. A change of the matching rule would reopen D4 and D-205.

**5. The stalled upload (BK-2).** The latency target of the captures becomes a number:

> During an upload that is blocked throughout, 600 captures are issued on independent monotonic deadlines, one each second, over 600 s. Each is durably acknowledged within 2 s of its issue, the last one included; the stall lasts until the last acknowledgement.

A shorter run with a moved clock may stay as an ordinary regression and does not count for the case.

*Why:* evidence §1 allows a test clock only for due dates, rotation and the 7-day overlay. No accepted text gives the target. The 2 s are a new choice.

**6. Situations that no command can produce (Q4-1, Q4-5).**

> Q4-1 (c) alone permits a fixture written while the daemon is stopped, after the durable entry and before the restart. It changes only the effective grant, by a consistent later revision. The sole failed precondition is the withdrawn right, shown by comparison with the authorized twin, through the real startup, decision and retry. This witnesses recovery only.
>
> In Q4-5 "run detection again" is replaced by a race: pause a real deferred detection after it has admitted the span, correct the same span, resume with a detector result that differs, and require that the correction and its generation survive. The sequence of ordinary corrections, history, restart and restore stays, as does the separate deferred detection of an uncorrected span. Mutant: a stale detection overwrites the correction. If admission excludes that race, a real rescan by the worker leaves the corrected span out while it processes an uncorrected one, and the report states the smaller coverage.

*Why:* no command can withdraw a right in that gap, and D4 has no command that runs detection again. Operations made only for a test would prove nothing more. This changes the trajectory of both cases.

**7. The size of a sent answer (D4 §13.2, C-13.2-11, V-60).** D4 §13.2 bounds a tool result by "its content bound plus the envelope bound of §10.10". §10.10 also allows a `search` answer a structure part of up to several thousand tokens. A correct answer to a search can therefore break §13.2. In §13.2 the words in brackets become:

> a tool result is at most the sum of its parts, each within its bound in §10.10: content, the structure part of a `search` answer, and the envelope; written with a 1 s timeout, after which it exits

C-13.2-11 and V-60 follow:

> Count the exact released parts as §10.10 does. `C_ref` is at most the class limit and the requested limit, if one is given; `G_ref` is at most the applicable structure limit, and zero outside `search`; both together stay within the remaining allowance; `E_ref` is between 1 and 256. The write is their sum. At a zero allowance the envelope alone is sent. At the content limit the envelope is still sent whole. X15 also exercises a structure larger than the content cap, a page of structure only, and an allowance that binds both parts together. Mutants: the structure is not counted; the whole write is capped at the content bound.

*Why:* the two sections contradict each other. **This raises the largest answer that §13.2 allows for a search, to what §10.10 already allows.** The timeout of 1 s, the forced exit and the 2 s of the barrier do not change.

**8. Similar labels (T55).** Add to the case:

> The named pair needs an eligible, open first key of the same kind; the offer comes before the second decision; both keys carry the cue for each other; no conflict is reported between them. Record which criterion of D4 §12.1 applied and, for the similarity, the pinned score and threshold. If the named pair is missed, T55 fails and the calibration is reopened.

*Why:* D4 §12.1 gives a rule with a provisional threshold. It does not promise that the named pair passes it.

## Not changed, only to be followed

The table resolves only the interpretations it states. The cases are checked again under the revised instructions before they count as passed.

| Case | What the text asks |
| --- | --- |
| T36, T46 | An independent complete replay for all facts of D4 §11, not commitments only |
| W-18 | An empty file may stand only for the starting fill of 8 GiB. Captures, indexing, embedding and maintenance do the growing, side by side, and the peak is measured. The separate refusal at 2 GiB stays |
| T143, CAP-1 | The answers of D4 §§10.4 and 16, with a complete negative control and separate cuts for candidates and work |
| F1-man | D4 §§8.1 and 9.2: restrictions set by the writer are not inherited; both jobs' input lists and the exclusions are checked |
| T04 | Core T04 with D4 §§14.2 and 14.4: a replacement that survives in a copy is kept; one that is lost is listed as missing and not reconstructed |

## Effect

- **Product.** Meant to be none. If a revised case fails, the product is repaired.
- **Tests.** V-3, CM-1, CM-6, W-23, Q4-1, Q4-5, V-60, BK-2 and T55 change; T36, T46 and W-18 are extended. Until then these cases do not count as passed.
- **Upstream.** No text of the core, D1 or D2 is changed. The limits of D2 §7.3 stay proposed defaults until they are calibrated.

## Changes from draft 1

F-A6-01 to -06 are taken, mostly in the reviewer's words, with the optional wording. Points 1 and 5 passed. The reviewer has not read draft 2.

## What would reopen it

A calibration of D2 §7.3 that names other limits; a bench result that shows a material loss for queries in two languages; a command that withdraws rights or runs detection again; a barrier that misses its 2 s because of a larger answer.
