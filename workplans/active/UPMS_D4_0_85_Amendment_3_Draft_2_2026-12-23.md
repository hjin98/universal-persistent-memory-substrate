# D4 0.85 · Amendment 3, draft 2: a deletion that meets a damaged index part

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with the wording of points 1 and 2 taken from Codex's review · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces draft 1 (`UPMS_D4_0_85_Amendment_3_2026-12-23.md`). The review of draft 1 is `UPMS_D4_0_85_Amendment_3_Sol_Review_2026-12-23.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§9.3 and 12.7;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), rows C-9.3-7 and C-12.7-1, and new rows X32 and C-12.7-11.

Both are in force by D-209, with Amendments 1 (D-210) and 2 (D-211), which do not touch these places.

## Why

A SERIOUS CHALLENGE raised by Codex. When a note is deleted, §12.7 makes the worker rewrite every index part that holds the note. If the stored bytes of such a part are damaged, it cannot be rewritten. The worker then tries again without end: the damaged part stays, the deletion stays at `purge_failed`, and nothing offers to index the other notes of that part again.

A Claude recheck found a worse case. A **correction** also makes the worker rewrite parts of A. If it meets a damaged one, the worker stops there each time. For the whole tenant, keys are then mostly no longer destroyed, deletions are not completed, and a rebuild of that scope's A is refused.

An index part is derived from the notes (R1, §9.5). It holds nothing that cannot be made again, so a damaged part need not hold up a deletion or a correction. A key that is only out of reach for a time is another case: there the part is sound and must stay.

## Text

**1. §9.3, the item that begins "Summaries are never edited".** Replace its first sentence by:

> Summaries are never edited. Merge and ordinary deletion rewrites publish new segments, with new summaries, built from the complete surviving input (R6 item 6). Deletion may instead discard a lost part under §12.7. Eligible spans left uncovered are delta spans under this section.

**2. §12.7, after its paragraph.** Insert:

> **Lost parts.** A rewrite discards a published part when its body is absent, when A lacks a recorded live segment-key wrap, or when the stored bytes required for the rewrite fail authentication, decoding, or required format or integrity checks under the obtained key while its lease is live. E1 and E2 require readable postings and regenerate dictionaries and statistics. A requires its vector body, summary and statistics. If a key cannot be obtained or kept, including failure to unwrap a stored wrap, or if a deadline, database or write error interrupts the step before commit, keep the part and rewrite work in place. After an uncertain commit, resume from the durable catalog and rewrite queue. For a deletion, report the failed surface and retry. Record the failure when the database is available.
>
> In the rewrite transaction, retire the lost part and remove its body and, in A, retire its segment key. Do the same for published A parts whose coverage depends on the lost part. Set back the affected published scan far enough to offer all uncovered eligible survivors to later indexing. Consume the rewrite entry in the same transaction. Discard affected building parts and their dependent pieces under the same worker locks and recheck staged coverage before publication. After commit, log the scope, tier and part identities with no content. The durable retirement and queue advance show the rewrite's disposition if a crash interrupts logging. The normal barrier, pin, replay, live purge and copy-closure rules continue to apply.
>
> Use the same A rule for a correction. A failed correction rewrite remains due. The controller reports the failure and continues its other duties when their dependencies are available. A requested rebuild of the served A version may replace parts while correction cleanup is pending, using eligible surviving inputs under the ordinary locks, barriers and publication checks. An incomplete rebuild may leave the affected part in place. Scope eligibility and containment still govern rebuilding. If the affected part cannot be replaced by that rebuild, the owner must recover access to the key or arrange an authorized repair before the rewrite can finish.

**3. Evidence 1.89.** In rows C-9.3-7 and C-12.7-1, add "or discards a lost part under §12.7" to the obligation on deletion, and add X32 to the evidence. Add the rows:

> | X32 PURGE-LOST | D4 §9.3, §12.7 | (a) In each tier, publish a part that holds a deletion target and a survivor, and in A also a part whose coverage depends on it. Change one byte of the stored body; separately, give the body an unknown format. Delete the target, and let later index work move the scan past the survivor before the purge. (b) In each tier, make the key service refuse during the rewrite, then restore it. (c) Damage an A part that a correction must rewrite, with a deletion due. (d) Damage the stored wrap of an A part's key, once with a deletion and once with a correction; then request a rebuild. (e) Pin the archive, and separately crash in the middle of the rewrite of a lost part | (a) The deletion reaches `purged_live`; no live table holds the bodies of the lost part and of its dependent part, and in A their keys are retired; before the next index work the survivor is found in the delta or reported unevaluated; after it, the survivor is in a published part. (b) The body is unchanged and the surface is reported as failed; once the key is back, the part is rewritten and the deletion completes. (c) The part is discarded, and both the correction's cleanup and the deletion complete. (d) The part stays until the rebuild replaces it; then the rewrite work completes. (e) Nothing changes under the pin or after the crash; the next step completes | Damage kept and retried; the scan not set back; a dependent A part kept; an outage treated as damage; the correction's rewrite skipped |

> | C-12.7-11 | A confirmed deletion discards lost derived parts and their dependent A coverage atomically, reoffers eligible uncovered spans, and retains parts and rewrite work across key access failures. X32 covers the injected local cases. T155, V-6, PURGE-M and X27 still supply their separate live-surface, mirror, replay and publication checks | X32 | covered |  |

## Changes from draft 1

| Finding | Answer |
| --- | --- |
| F-A3-01, a damaged stored wrap of an A key cannot be told from a refusing key service | Taken. The part stays; a requested rebuild of the served version replaces it, also while a correction is pending. Where such a rebuild is not possible, the owner must repair. This is a stated limit. |
| F-A3-02, name the bytes that a rewrite needs in each tier | Taken, in the reviewer's words. |
| F-A3-03, dependent parts, building parts, crash and pin | Taken, in the reviewer's words. |
| F-A3-04, what stays behind after the purge, and when a survivor stays unindexed | Taken by the last sentences of point 2; §§12.6, 14 and 15 are unchanged. |
| F-A3-05, corrections and other stalled reads | Corrections: taken. The others are limits, below. |

My only change to the reviewer's words: in point 1 I kept "segments … built from the complete surviving input (R6 item 6)" from the text in force, and I gave point 2 its heading.

## Effect

- **Product:** `purge.py` treats damaged bytes like a missing body, which it already discards. `index_jobs.py` lets a requested rebuild of the served A version through while a correction is pending. The candidate code is in this branch.
- **Safety.** If a fault in the program gave a wrong key, sound parts would look damaged and be discarded. Only parts that a deletion or a correction must rewrite are at risk, and they are made again from the notes. No note can be lost this way.
- **Schema, limits:** unchanged. Material realized record: the log line, and the retired rows of the catalog. Inspectability surfaces: none beyond them.
- **Upstream:** none. Core 6.34 §§12.3 and 12.4 allow derived data to be purged or made again.

## Limits

- **Damage found without a deletion or a correction:** a search reports the part as unevaluated, and an A merge that meets it waits and tries again. `upms rebuild` (§9.5) repairs both. Nothing starts that rebuild by itself.
- **A damaged stored wrap** in a contained scope, or of a version that is not served: the owner must repair.
- **The scope's own index key or a key service that stays away:** the deletion waits, as before.
- **The queue:** one failed deletion can keep a later failed one waiting.
- **Damaged hub lines or registry entries** during a key rotation, and damage of the notes or of PostgreSQL itself, are not covered. The last two are a matter of restore (§14).

## What would reopen it

A tier whose parts hold something that cannot be derived again from the notes.
