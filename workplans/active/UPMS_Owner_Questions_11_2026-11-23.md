# UPMS Owner Questions, Set 11: Increments 10a to 14a (23 November 2026)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 10 (`UPMS_Owner_Questions_10_2026-11-23.md`), whose five questions stand.

**Increment 10 is split, as increment 8 was.** I made the split as a regular decision:
- **10a** is the part that needs no model: author renderings and rule-based E2.
- **10b** (chunks, embeddings, tier A) waits for the model download, set 10 question 4b.

**Where things stand (all records under `workplans/active/`):**

| Increment | Independent review (Claude) | Extra review (Astra, Sol's family) | Branch and tip |
| --- | --- | --- | --- |
| 10a: renderings, rule-based E2 | PASS, round four | PASS, round four | the working branch, code at `1b8f316` |
| 12: session capture, checkpoints, grants | PASS, round two | PASS, round two | `upms-increment-12` at `6d2618a` |
| 13a: coordination, continuation, overview | PASS, round five | PASS, round five | `upms-increment-13a` at `def7a8c` |
| 13b: correction, suppression, redaction | PASS, round four | NO-PASS only on question 6, no other blocker | `upms-increment-13b` at `07be746` |
| 14a: deletion, purge, key destruction | PASS, round two | NO-PASS only on question 8's residue, no other blocker | `upms-increment-14a` at `0234f8f` |

**What every PASS still needs:**
- **For all:** the full suite, the Unix-socket run and the hand mutants.
- **10a's mutant run** has been going since 17:12 UTC.
- **12 to 14a** are each stacked on the previous one. I verify them together on 14a's tip, in `.dev/wt14`: one full suite, one Unix run and one combined mutant run, one heavy run at a time.

**Increments 13 and 14 were split as 8 and 10 were**, as regular decisions under D-147:
- **13:** 13a and 13b, now both built;
- **14:** 14a, built; 14b, the archive operations, is not yet built.

Increment 11 (retrieval) comes after 12. It needs 10b's tier A in part, and your answers to set 10's questions 1 and 2.

**How the work was done.** Sol (GPT-6.2, OpenAI family) wrote all of it, putting Codex's weekly usage first as you asked. A fresh Claude reviewer gave each increment its independent review, and Astra gave the extra review. Claude made a few small integration fixes, all disclosed in the requests and covered by Astra:
- UTC times;
- two test bounds;
- one test connection.

**A dating error.** Some records written today by me, and by the reviewers who copied them, are dated 24 November; it was still 23 November. They are frozen, so the error stays in them.

Increment 10a raised three gaps in accepted authority. None blocks the increment. I recommend folding all three into the D4 0.52 and annex revision proposed for set 10's questions 1 and 2, so that one outside review covers them all.

## 1. The `via` value for declaration and tag matches (SC-I10A-01, SC-I10AC-01)

**The gap.** Annex 6.28 R4 and D4 §10.5 allow three `via` values: `original`, `extraction` (an E2 rule match) and `rendering_insertion`. But D4 §8.4, §9.2 and annex R2 also put declared index terms, referents and restriction tags in E2. A match through one of them is not a rule match, so none of the three values describes it truthfully. Both reviewers sustain this.

**What the implementation does now.** It conforms to the accepted list:
- a declared term, referent or tag is reported as `via: original`, being a field the original record itself records;
- the route fact's `kind` names exactly which field matched.

**Recommendation:** add distinct values, `declaration` and `tag`, to annex R4 (D3) and D4 §10.5 (D4). Increment 11 is the first to serialize `via` to an agent, so this should be settled before it.

## 2. E2 in the segment table (editorial)

**The gap.** D4 §5.2 lists the segment tiers as `E1` and `A`, with an analyzer or embedding version. But §9.3 and §9.5 require published and rebuilt E2 sets.

**What the implementation does now.** Migration 9 adds the `E2` tier and an `extractor_version`. Both reviewers read this as the plain reading of an editorial gap.

**Recommendation:** add both to §5.2 in D4 0.52.

## 3. "Invokes no processor" (editorial)

**The gap.** D4 §24's R-24 says rule-based E2 "invokes no processor". D4 §9.2 says rule extraction commits its processing record "before the processor receives input".

**The reading.** Both reviewers read R-24 as "no processor that needs an eligibility binding or restore review". The implementation records every E2 job as processing and checks no processor eligibility for it.

**Recommendation:** clarify the wording in D4 0.52.

## 4. Start-up recovery from a backup (SC-I12C-01, increment 12)

**The gap.** D4 §8.2 step 7 says that start-up recovers a lost payload from "the mirror or the newest backup that holds it". But §14.5 encrypts every archive to the recovery public key. The private half comes only from your kit, on an authorized restore (§14.4, §14.5). So in archive mode, the pilot's bound mode (profile §3.5), an unattended start cannot read any backup. Both reviewers agree; evidence X26's backup branch cannot be realized as written.

**What the implementation does now.** Start-up completes interrupted local publishes. A payload with no local copy is reported `payload_unavailable` and listed for repair; no text is ever invented. The mirror branch comes with the replica, in increment 15.

**Two ways to resolve it:**
- **(a)** The backup branch becomes an owner-authorized repair that you run with the kit. Start-up keeps listing the payload until then. This keeps key custody unchanged.
- **(b)** A payload backup that start-up can read, with its custody stated. This weakens custody.

**Recommendation:** (a), in D4 0.52, with the repair placed at increment 16 beside the other restore branches.

## 5. Whether a writer may learn that a hidden registry key exists (SC-I13A-A01, increment 13a)

**The gap.** D4 §5.2 makes a registry key's identifier unique within its scope, whoever can read it. Core §5.4 lets any write holder extend the registry. Core AC1 and F3 forbid leaking a record's existence. So when a session asks for a new key whose identifier equals one it cannot read, UPMS must either refuse, which tells the session the hidden key exists, or create a duplicate, which breaks uniqueness. Sol raised this; both reviewers sustain it. Neither D4 nor D3 says whether such an equality test is allowed.

**Its reach in this slice is narrow:**
- only keys carrying a writer-set restriction tag, which no one can read in this slice, since no tag has semantics yet;
- and, from increment 14, deleted keys whose identifier digest survives.

Callers with write but no read never reach it. There is one human user, and the disclosure reaches only your own sessions, about your own hidden keys.

**What the implementation does now.** It keeps the D4 uniqueness constraint and refuses the duplicate. The challenge is recorded as open.

**Three ways to resolve it (D4 §5.2 and §12.1, with a D3 question on core §5.4):**
- **(i)** Uniqueness among the keys the caller can read, so a collision with a hidden key gets a distinct identity.
- **(ii)** Registry keys carry no writer-set tags in this slice.
- **(iii)** An explicit statement that write holders may test identifier equality. Core takes this line for objections, under D-92: existence is "not promised confidential".

**Recommendation:** (iii) for this slice, with (ii) as a fallback, and the digest purged with the key at increment 14. I would draft it into D4 0.52 for review.

## 6. Evidence V-12's restart oracle (SC-I13B-A01, increment 13b)

**The gap.** Evidence 1.53's V-12 interrupts a redaction mid-transaction and expects "neither half present after restart". But D4 §14.2 makes ordinary start-up complete a durable pending operation whose staged replacement and preconditions survive. After that restart, both halves, the replacement and its barrier, are present together. Sol raised this. Astra sustains it as a contradiction between accepted texts. The Claude reviewer reads it as a wording defect, since V-12's intent (one transaction, never a split) is realizable and is tested.

**What the implementation does now.** It checks both observation points. After the interrupted transaction, neither half is present. After an ordinary restart, both are present, atomically, with the stage consumed.

**Recommendation:** amend V-12 in evidence 1.54 to name both observation points:
- after the interrupted transaction, neither half;
- after an ordinary restart, both when §14.2 completes the entry, otherwise the applicable void, never one half.

Keep a true two-transaction negative case. I would draft it with the D4 0.52 changes.

## 7. Whether a correction's replacement text is exempt from the scope quota (increment 13b)

**The question.** Core §8.6 reserves capacity "for deletion, correction and quarantine barriers and purge", and refuses "new nonessential capture" at quota. The reviewers read it differently:
- **Astra:** the correction, with its replacement text, is the barrier, so it is exempt.
- **The Claude reviewer:** only the barrier, the withholding of the old revision, is exempt. Without a bound, a session at quota could add up to 1 MiB per correction, indefinitely.

**What the implementation does now (D-147, Claude's decision).** It takes the conservative reading:
- redaction, retraction and the barrier itself proceed at quota;
- a correction's replacement bytes are checked against the quota before admission;
- at quota, the wrong text can still be withheld at once by retraction or redaction, and the corrected text added once the quota is raised.

**Recommendation:** state it in D4 0.52 §16: "barrier content that adds bytes, such as a correction's replacement, counts against the scope quota; the barrier itself does not".

## 8. What a deletion's confirmation may reveal (SC-I14A-A01, increment 14a)

**The question.** D4 §12.6 refuses a confirmation with `preview_changed` when "any effect" changed since the preview. Core §12.3 says a preview "discloses nothing about scopes the requester cannot read". If hidden dependents, such as notes in a scope the requester cannot read that cite the target, count as effects, then a confirmation refused after one is added reveals that someone wrote it. Sol raised this.
- **Astra** sustains it as an authority conflict for D3.
- **The Claude reviewer** reads the authority as already consistent: the effects are the preview's effects, which are limited to what the caller may read, and evidence X11 separates the two cases.

**What the implementation now does (D-147, Claude's decision).** It takes the visible-effects reading:
- **the confirmation binds:** the targets, the units acted on, the visible rows, the bulk classification and the caller's rights on the scopes they touch;
- **hidden dependents:** they survive the deletion and are never acted on, so they do not refuse a confirmation.

**One residue remains.** A rendering of the target holds the target's own bytes, so it is purged even when the requester cannot read it, and its appearance can still refuse a confirmation.

**Recommendation:** ratify the visible-effects reading in D4 0.52 §12.6, with the hidden-rendering residue stated: either accepted as a limit, or handled by a D4 rule.

## 9. When a purged unit's key can be destroyed while archives continue (SC-I14AR-C01, increment 14a)

**The gap.** D4 §15 destroys a purged unit's key "when the last backup holding it rotates". But every archive dumps the key inventory (§14.5), so each archive cut after the purge holds the pending key's wrapped form, and the archive policies always keep one current archive. The key is therefore never destroyed while archiving continues, and the deletion never reaches `complete`. D4 §5.2 and annex R11 instead hold a key only "while a backup holding what it protects survives".

**What the implementation does now.** It follows §15 literally, after Astra's finding: it is safe (no key is destroyed while a known copy of its wrapped form exists) but not live.

**Two ways to resolve it (D4 §15, with §5.2 and §14.5):**
- **(a)** Archives cut after a key goes `destroy_pending` do not carry its wrapped form, for example by keeping pending wrapped forms in a store that is not archived.
- **(b)** Adopt §5.2's wording: a later archive's copy is listed, but does not hold destruction back, and no erasure is claimed while it exists.

**Recommendation:** (a), which keeps the erasure claim honest. I would draft it into D4 0.52.


## 10. Merging the increment branches

**The branches.** Increments 12, 13a, 13b and 14a are stacked branches: `upms-increment-12`, then `-13a`, `-13b`, `-14a`, each a worktree under `.dev/`. AGENTS.md allows a merge only when you ask.

**Recommendation:** once their combined verification passes, merge `upms-increment-14a` into the working branch `upms-candidate-6-d1-formulation`; it carries all four.

## 11. The record of this set, for reference

**The review records:**
- **Requests:** `UPMS_Review_Request_Slice_1a_Core_Increment_*`.
- **Reviews:** `UPMS_Slice_1a_Core_Increment_*_{Claude,Astra}_Review.md`, with repairs rounds under the same names.
- **Briefs and reports to Sol:** `.dev/runs/s10a` to `s14ar1`, untracked.

**Stated limits** are in each increment's readings in `src/upms/README.md` (I-99 to I-144), and in its not-yet-implemented list.
