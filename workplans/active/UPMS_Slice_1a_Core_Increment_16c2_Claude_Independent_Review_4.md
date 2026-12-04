# UPMS Slice 1a-core, increment 16c-2 (indexing): independent review, round four

**Reviewer:** Claude Opus 5.5 (Anthropic), 4 December 2026, the coordinating session. **Author of the code:** GPT-6.2 Sol (OpenAI). **Governing protocol:** SSDP 7.2.1. This is a review record; it accepts nothing.

**Subject:** the changes to `17ed6a3` committed together with this record. **Scope:** the one blocking finding of round three (`UPMS_Slice_1a_Core_Increment_16c2_Claude_Independent_Review_3.md`) and its first two recorded limits.

## Verdict: PASS, with the recorded limits below

| Item | Disposition | Evidence |
| --- | --- | --- |
| F-16C2-R3-01: a span retried during a rebuild is counted twice in ranking | **Closed** | `index.coverage` gives each span to the first compatible segment in catalog order. Round three's `q_twice.py`, unchanged: 6 documents of 6 (7 before), and the span's own term counts (2, not 4). A purge still reaches both copies |
| One unreadable record stops a version change, holds a rebuild open and pauses merging | **Repaired** | Read. The replacement is published only if every other span is covered, the missing ones failed at least twice, and another input was read now. The missing spans stay in the delta with their reason and retry time. Sol's test covers a local failure, a whole-store outage and the recovery after it |

I checked one risk of the new similarity filter: a text window is dropped unless its first span belongs to the segment it is read from. The worker stores each window under that same span, so the owning segment always holds it.

## Recorded limits

- A capture embedded over several segments, retried in part while a rebuild splits it at another place, could leave a few windows out of similarity results until the next rebuild. I did not construct this case.
- Search takes 2.7 to 3.1 s at 12,000 spans, above the 2 s budget. It is planned for the next round.
- Round three's uncovered areas stand, except those named here.

## What I ran

`q_twice.py` on PostgreSQL over loopback, at `nice -n 19`. The test modules (141 tests) and both mutants are Sol's claims until the merged suite runs.

**Findings:** none beyond the limits. **Realized results:** none; synthetic fixtures only. **Variants:** none. **Tensions with D1/D2:** no new search. No agents were launched.
