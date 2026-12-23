# D4 0.85 · Amendment 3, draft 3: a deletion that meets a damaged index part

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with most of the wording of points 1 to 3 taken from Codex's two reviews · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces drafts 1 and 2 (`UPMS_D4_0_85_Amendment_3_2026-12-23.md` and `…_Draft_2_…`). Their reviews are `UPMS_D4_0_85_Amendment_3_Sol_Review_2026-12-23.md` and `…_Sol_Review_2_…`. The code has its own review, `UPMS_D4_0_85_Amendment_3_Code_Claude_Review_2026-12-23.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§9.3 and 12.7;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), rows C-9.3-7 and C-12.7-1, and new rows X32 and C-12.7-11.

Both are in force by D-209, with Amendments 1 (D-210) and 2 (D-211), which do not touch these places.

## Why

A SERIOUS CHALLENGE raised by Codex. When a note is deleted, §12.7 makes the worker rewrite every index part that holds the note. If the stored bytes of such a part are damaged, it cannot be rewritten. The worker then tries again without end: the damaged part stays, the deletion stays at `purge_failed`, and nothing offers to index the other notes of that part again.

A Claude recheck found a worse case. A **correction** also makes the worker rewrite parts of A. If it meets a damaged one, the worker stops there each time. For the whole tenant, keys are then mostly no longer destroyed, deletions are not completed, and a rebuild of that scope's A is refused.

The worker can discard a damaged part and offer its eligible uncovered spans to later indexing when their inputs and processors are available. A failed key access leaves the body's integrity undetermined and keeps the part for retry or repair.

## Text

**1. §9.3, the item that begins "Summaries are never edited".** Replace its first sentence by:

> Summaries are never edited. Merge and ordinary deletion rewrites publish new segments, with new summaries, built from the complete surviving input (R6 item 6). Deletion, or a rewrite of A after a correction, may instead discard a lost part under §12.7. Eligible spans left uncovered are delta spans under this section.

**2. §12.7, after its paragraph.** Insert:

> **Lost parts.** A rewrite discards a published part when its body is absent, when A lacks a recorded live segment-key wrap, or when the stored bytes required for the rewrite fail authentication, decoding, or required format or integrity checks under the obtained key while its lease is live. E1 and E2 require readable postings and regenerate dictionaries and statistics. A requires its vector body, summary and statistics. If a key cannot be obtained or kept, including failure to unwrap a stored wrap, or if a deadline, database or write error interrupts the step before commit, keep the part and rewrite work in place. After an uncertain commit, resume from the durable catalog and rewrite queue. For a deletion, report the failed surface and retry. Record the failure when the database is available.
>
> In the rewrite transaction, retire the lost part and remove its body and, in A, retire its segment key. Do the same for published A parts whose coverage depends on the lost part. Set back the affected published scan far enough to offer all uncovered eligible survivors to later indexing. Consume the rewrite entry in the same transaction. Discard affected building parts and their dependent pieces under the same worker locks and recheck staged coverage before publication. After commit, log the scope, tier and part identities with no content. The durable retirement and queue advance show the rewrite's disposition if a crash interrupts logging. The normal barrier, pin, replay, live purge and copy-closure rules continue to apply.
>
> Use the same A rule for a correction. A failed correction rewrite remains due. The controller reports the failure and continues its other duties when their dependencies are available. One failed rewrite, of a deletion or a correction, does not keep later ones waiting: the controller goes on to the next one that is due and comes back to the failed one. A requested rebuild of the served A version may replace parts while correction cleanup is pending, using eligible surviving inputs under the ordinary locks, barriers and publication checks. It does not take over a building part that waits for the correction's rewrite, nor the building parts that depend on it. An incomplete rebuild may leave the affected part in place. Scope eligibility and containment still govern rebuilding. If the affected part cannot be replaced by that rebuild, the owner must recover access to the key or arrange an authorized repair before the rewrite can finish.

**3. Evidence 1.89.** Replace the obligations of two rows, and add X32 to the evidence of both:
- C-9.3-7: "Summaries are never edited. Merge and ordinary deletion rewrites publish new segments from the complete surviving input. Deletion, or a rewrite of A after a correction, may discard a lost part under §12.7."
- C-12.7-1: "Purge independently rewrites target-holding segments and publishes their replacements atomically, or atomically discards lost parts under §12.7."

Add the rows:

> | X32 PURGE-LOST | D4 §9.3, §12.7 | (a) In each tier, publish a part that holds a deletion target and survivors before and after it, and in A also a part whose coverage depends on it. Change one byte of the stored body; separately, give the body an unknown format. Delete the target, and let later index work move the scan past the survivors before the purge. (b) In each tier, make the key service refuse during the rewrite, then restore it; separately, let the lease end while a damaged body is read. (c) Damage an A part that a correction must rewrite, with a deletion due. (d) Damage a stored A wrap once with a deletion and once with a correction in an eligible scope of the served version; then request a rebuild. (e) In A, inject an archive pin and then, in a separate tick, an exception after the rewrite but before commit. (f) Queue two corrections in two scopes and make the first fail for good; separately, make a deletion fail for good with a correction and a second failed deletion behind it. (g) Stage a part of a rebuild, correct a note in it, and let the requested rebuild go on before the cleanup | (a) The deletion reaches at least `purged_live`. The tier's live body table no longer holds the retired part or its dependent A tail, and in A their keys are retired; no live segment key is without a segment. Before indexing, E1 finds the survivors in the delta, A lists them as waiting for embedding, and E2 reports the structural route pending. The next index work publishes the survivors in each tier. (b) The stored body is unchanged and the tier reports a failed surface. After key access returns, the rewrite or the discard succeeds, the survivors are indexed and the deletion reaches at least `purged_live`. (c) The damaged part is discarded, the correction queue drains, and the separate deletion reaches at least `purged_live`. The old revision's payload is retained for historical fidelity. (d) The body stays and rewrite work remains due. A completed requested rebuild replaces the part, then rewrite work drains. (e) The pin leaves the body in place. After rollback the old body, live key and queued rewrite remain. Retry retires the part and key, reaches at least `purged_live`, and reoffers the survivors. (f) The later correction and the later deletion complete, and A indexing goes on in the healthy scope; the failed item stays due and reported. (g) No published part holds a vector of the corrected note | Damage kept and retried; the scan not set back, or only to the end of the part; a dependent A part kept; an outage or an ended lease treated as damage; the correction's rewrite skipped; a failed item kept at the head of the queue; the staged part published |

> | C-12.7-11 | A confirmed deletion discards lost derived parts and their dependent A coverage atomically, reoffers eligible uncovered spans, and retains parts and rewrite work across key access failures. One failed rewrite does not keep later ones waiting. X32 covers the injected local cases. T155, V-6, PURGE-M and X27 still supply their separate live-surface, mirror, replay and publication checks | X32 | covered |  |

## Changes from draft 2

| Finding | Answer |
| --- | --- |
| F-A3-07, X32 claims more than its tests show | Taken, in the reviewer's words for the cells (a) to (e) and the two older rows. A real process crash is not claimed. |
| F-A3-08, the reasons, safety and limits promise too much | Taken, in the reviewer's words. The queue limit is different here, because the next row changes the rule. |
| F-A3C-01 of the code review, a stuck correction or deletion holds later ones | Taken: a sentence in point 2 and the cases (f). |
| F-A3C-02, a rebuild publishes a part that was staged before the correction | Taken: a sentence in point 2 and the case (g). |
| F-A3C-04, mistakes that X32 did not catch | Taken: survivors before and after the target, the lease that ends, and the key without a segment. |
| Remarks of the code review on the text | Taken: corrections named in point 1, and the sound dependent parts under Safety. |

The second review closed F-A3-01 to -06 in the operative text.

## Effect

- **Product:** `purge.py` treats damaged bytes like a missing body, which it already discards. `index_jobs.py` lets a requested rebuild of the served A version through while a correction is pending. The candidate code is in this branch.
- **Safety.** A wrong key returned as usable can make a sound part fail validation. Discard can also retire dependent A coverage, including healthy parts when the catalog cannot identify which prefix supplied it. Discard leaves canonical inputs untouched.
- **Schema and configured bounds** are unchanged. Retired catalog rows and queue state are the durable record. The worker logs discarded identities after commit. Material realized record: these. Inspectability surfaces: none beyond them.
- **Upstream:** none. Core 6.34 §§12.3 and 12.4 allow derived data to be purged or made again.

## Limits

- **Search and merge.** Search reports affected work as unevaluated when it detects damage in bytes it needs. An A merge that cannot read a carried part defers and retries. Neither detection queues a rebuild. An authorized rebuild can replace affected parts when it completes coverage for the eligible served version. The staged presence checks can admit damaged bytes. A fresh rebuild that replaces those parts can recover. Containment, a retained other-version part, unavailable inputs or an incomplete rebuild can leave work due and require authorized repair.
- **A long requested rebuild** can keep the cleanup of a correction waiting until it ends.
- **Older limits that stay:** a refusal of the scope's own key, damaged hub lines or registry entries during a key rotation, and recovery of canonical data (§14).

## What would reopen it

A tier whose parts hold something that cannot be derived again from the notes.
