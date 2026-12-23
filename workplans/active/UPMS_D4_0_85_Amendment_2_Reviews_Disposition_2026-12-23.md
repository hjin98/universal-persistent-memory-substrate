# D4 0.85 · Amendment 2 · answers to its four outside reviews

23 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), author of the amendment · Codex (GPT-6.2 Sol) reviewed every draft. Draft 4 is what the owner is asked to ratify: `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md`, SHA-256 `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c`.

| Review | Verdict | Findings | Answer |
| --- | --- | --- | --- |
| 1, of draft 1 | NO-PASS; agrees that the checkpoint comes first | F-A2-01 to -05 | Taken in draft 2 |
| 2, of draft 2 | NO-PASS, with exact wording | F-A2-06 to -09 | Taken in draft 3, in the reviewer's words |
| 3, of draft 3 | NO-PASS on two sentences, with exact wording | F-A2-10, F-A2-11 | Taken in draft 4, in the reviewer's words |
| 4, of draft 4 | NO-PASS | F-A2-10 and -11 closed; the replacements "introduce no conflict in the reviewed clauses". F-A2-12, "inherited from drafts 1–3", on §10.10 | Below |

## F-A2-12: not a point of this amendment

**The case.** A walk of two pages: a 500-token page, then a 400-token page. After the first, the task has 550 tokens left. The reader continues with `max_content: 0`. The answer offers a restart at page one. The restart sends the first page again, and 50 tokens are left for the second.

**Why it does not hold the amendment back.**
- It is a property of §10.10 for every operation with pages, with or without a checkpoint. Amendment 2 does not change §10.10.
- Reading R-40, ratified with D4 0.85, names this cost: a recovery on a later page starts at the first page, and "the earlier pages are sent and charged again". What would reopen it is also named there: "restarts observed to exhaust task allowances". None has been observed; no instance is deployed.
- The reader is not stuck. After the restart the allowance no longer holds the next page, and §10.10 then offers the owner's escalation. The first continuation token also stays usable for its hour, with a larger `max_content`.
- So the rule is defined, and its cost is one page sent twice, before the owner is asked. The reviewer is right that a direct escalation would be better there.

**What happens to it.** Kept for the next revision of D4: on a later page, judge the allowance against the pages that a restart must send again as well. The challenge stays open under that heading until then; this disposition does not close it.

## Limits

The last formal verdict is NO-PASS. The owner decides with that known. I judge that nothing is open in the clauses that the amendment changes. This is the author's reading; Codex has not confirmed it.

**Null envelope.** I read the four reviews, §§10.8 to 10.10, R-40 and R-41, and the recovery code of `overview.py` and `delivery.py`. I did not run the case of F-A2-12. **Variants:** four drafts in order, each changed after a review.
