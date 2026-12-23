# D4 0.85 · Amendment 3, draft 1: a deletion that meets a damaged index part

23 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs an outside review and the owner's ratification.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§9.3 and 12.7;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), new rows X32 and C-12.7-11.

Both are in force by D-209, with Amendments 1 (D-210) and 2 (D-211), which do not touch these places.

## Why

A SERIOUS CHALLENGE raised by Codex in its report on search round 6. When a note is deleted, §12.7 makes the worker rewrite every index part that holds the note. If the stored bytes of such a part are damaged, it cannot be rewritten. The worker then tries again without end: the damaged part stays, the deletion stays at `purge_failed`, and nothing offers to index the surviving notes of that part again. Codex showed this in all three tiers by changing one byte.

An index part is derived from the notes (R1, §9.5). It holds nothing that cannot be made again. So a damaged part need not hold up a deletion. A key that is only out of reach for a time is another case: there the part is sound and must stay.

## Text

**1. §9.3, the item that begins "Summaries are never edited".** After "built from the complete surviving input (R6 item 6)" insert:

> , except that a deletion discards a lost part (§12.7)

**2. §12.7, after its paragraph.** Insert:

> **Lost parts.** A segment in E1, E2 or A is **lost** when
> - its stored body is missing or incomplete; or
> - in A, it has no live segment key; or
> - its key was obtained and its key lease is live, but the stored bytes fail authentication, decoding, or the checks against the segment's catalog entry.
>
> When the worker has to rewrite a lost segment, it discards it instead. In one transaction it retires the segment, removes its body, retires the segment's own key where it has one (A), and sets back the tier's scan for spans to index, so that later index work finds every surviving span that the segment covered. In A it also discards the segments whose coverage depends on the lost one. The surviving spans are then part of the delta (§9.3). The deletion goes on with its next step. The log names the scope, the tier and the segment, and no content.
>
> A segment is not lost because its key cannot be obtained or kept, a lease or a deadline ends, or PostgreSQL reports an error. The worker then discards nothing, reports the failed surface, and tries again.
>
> The same holds when A is rewritten after a correction (§9.4). A failure there does not keep the worker from its other duties.

**3. Evidence 1.89.** Add the row:

> | X32 PURGE-LOST | D4 §9.3, §12.7 | In each tier, publish a segment that holds a deletion target and a survivor, and in A also one whose coverage depends on it. Change one byte of the stored body; separately, store a body of an unknown format. Delete the target. Separately, make the key service refuse during the rewrite, then restore it. Separately, damage an A segment that a correction must rewrite, with a deletion due | With damaged bytes the deletion reaches `purged_live`; no live table holds the segment's body, and in A its key is retired; before the next index work, the survivor is found in the delta or reported unevaluated; after it, the survivor is in a published segment. With the key refused, the body is unchanged and the surface is reported as failed; after the key is back, the segment is rewritten and the deletion completes. The damaged correction does not hold up the deletion | Damage kept and retried; the scan not set back; a dependent A segment kept; an outage treated as damage |

and the row:

> | C-12.7-11 | A deletion discards a lost segment and its survivors are indexed again; an unreachable key loses nothing | X32 | covered |  |

## Effect

- **Product:** `purge.py` treats damaged bytes like a missing body, which it already discards in this way.
- **Safety.** If a fault in the program gave a wrong key, sound parts would look damaged and be discarded. Only parts that a deletion or a correction must rewrite are at risk, and they are made again from the notes. No note can be lost this way.
- **Not covered:** damage found by a search, without a deletion. It is reported as unevaluated, and `upms rebuild` (§9.5) repairs it. Damage of the notes or of PostgreSQL itself is a matter of restore (§14).
- **Schema, limits:** unchanged. Material realized record: the log line. Inspectability surfaces: none beyond it.
- **Upstream:** none. Core's deletion rules ask for the target's removal, which this makes possible.

## What would reopen it

A tier whose parts hold something that cannot be derived again from the notes.
