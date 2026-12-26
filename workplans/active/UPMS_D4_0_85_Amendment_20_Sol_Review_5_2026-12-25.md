# Amendment 20 draft 5 · Sol review · 25 December 2026

**Vote 1 (work status, comparison refusal and Chinese hint) — PASS for owner ratification.** W-53 now agrees with §20 on when silence can be exact across restart.

**Vote 2 (repair list and unfinished reads) — PASS for owner ratification.** Limits accurately describes the source behavior and the witness still owed under §8.2 and W-79.

## SERIOUS CHALLENGE

**SC-A20-01** remains open against the accepted D4 §20 and W-53/W-54 until the owner disposes of it. Text 1 and its witnesses now give a consistent answer to the challenge about exact ages and counts. No new Serious Challenge.

## Findings by weight

**Must.** None. F-A20-25 and F-A20-26 are resolved.

**F-A20-27 · Limit · Vote 2.** `src/upms/daemon.py:444` can replace the full repair list during a live-mirror refresh. Draft 5's note correctly applies §8.2's duty to preserve completed removals to that path. W-79 starts without the replica and leaves that path unwitnessed.

**F-A20-28 · Limit · Owner-facing introduction.** The opening names drafts 1 to 3 as superseded and omits draft 4, which also received two NO-PASS verdicts. The title and the hash-bound note identify the current subject. In the opening paragraph, replace the sentence beginning “It replaces drafts” with “It replaces drafts 1 to 4, which did not pass review.”

## Confirmation of the two repairs

The direct diff matches `scratch/draft4-to-5.diff`. Reconstructing draft 5 from draft 4 with the two verbatim repairs, the title change and the note under “The texts, for the reviewer” gives a byte-for-byte match. The note's draft 4 and review 4 hashes match the files.

**F-A20-25 · W-53, Restart.** The exact replacement appears in the requested place.

> Require the exact age if the service has established the request time and has gap-free evidence of no later request up to the read.

This matches §20's *Last asking*. With continuous observation only from 50 s, the read at 100 s gives unknown and the read at 200 s gives at least 150 s. A greater bound needs an earlier start to the same uninterrupted silence. With a known request at 0 s and gap-free evidence through the reads, the exact ages are 100 s and 200 s.

**F-A20-26 · Limits, “Not built”.** The exact replacement appears in the requested place.

> The merged kit repair and recheck paths now remove entries individually. W-79 still needs to show that overlapping kit repair and recheck preserve both completed removals.

`src/upms/restore_command.py:387,413` and `src/upms/daemon.py:416–422` support the per-entry claim. §8.2 requires concurrent updates to preserve completed removals. W-79 checks whether both entries stay removed after overlapping kit repair and recheck, and permits serialized updates. The source reading establishes how the removals are written. The witness is still pending.

## What I examined and what was outside scope

- I prepared textual evidence for the two owner votes under SSDP 7.2.1, with authority through D-225. I compared draft 4, review 4, draft 5 and the supplied diff, verified the five base hashes, read the affected clauses and witnesses, and checked the three repair-list paths in source. All material findings from the tool checks are above. I used no agents.
- I produced, ran and reviewed no realized product results. I ran no product tests, reopened no other vote text, and examined no earlier raw runs, clock-step behavior, live-mirror concurrency in operation, or implementation qualification. The pass applies to the text votes.
- I compared two document variants, Claude's draft 4 and draft 5, with Sol review 4 supplying the repair wording. Draft 5 was fixed as the subject. I checked exact uptake, fit with the governing clauses, and whether the witnesses could judge a conforming service. I selected no product or test variant and changed no subject after checking it.
- Neither verdict relies on a consequential D1 or D2 judgment. I did no new search for upstream tensions. Upstream issue records and external or private records were outside this check.

**Subject SHA-256** (`UPMS_D4_0_85_Amendment_20_Draft_5_2026-12-25.md`)

`0d460470827c7811c0cd9139deeee676985032ac8c8737f6da01a0f039832344`
