# Review of UPMS 16c D4 migration contract proposal 0.15

**Candidate:** `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md`, declared SHA-256 `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417`. This was a tool-free session. I reviewed the supplied text under its declared digest and computed no hash. I ran no tests.

**Verdict: PASS, with recorded limits.** 0.15 is a coherent specification basis for staged implementation and qualification of the ratified 0.3 pilot. I found no unsafe path that survives the text.

The remaining findings fall into three groups:
- clarifications to close before the gate they affect;
- one D3 traceability record;
- missing D4 evidence.

None blocks staged work. This verdict does not grant D4 ratification, profile qualification or admission, adoption, or increment acceptance. The 0.13 public pre-write refusal stays in force, with zero qualified profiles.

## Re-test of F14-01 to F14-09

| Finding | Status | Basis in 0.15 |
|---|---|---|
| F14-01, unlink publication and forward selection | **Resolved** | The clause table replaces M3 Publication for enrolled instances: "Unlink supplies no validation, selection or release authority." Settled-absence rows in M7 grant nothing. Forward validation durably selects the original "through the same authority". The order is selection, terminal seal, proof/credentials/mirror, release decision, then journal cleanup last. My 0.14 counterexample (unlink, crash, serve) now hits the M7 row "no publication authority" and the `migration_started, no selection` row. |
| F14-02, 0.13-aware builds lose the fence early | **Resolved** | Supervision excludes 0.13-aware builds. The intent (forward) or the private-stage marker (corrected) is kept through terminal seal and the release decision, and cleared last under both locks. Restart after the release decision does idempotent cleanup only. |
| F14-03, reverse coverage | **Resolved in design** | M3.4 requires each position from the ordinary-archive cut to the image cut to be either an authenticated decision or a profile-enumerated typed unlogged transaction with independently bound writer evidence. Rows claiming log provenance across the cut are checked as well. Export equality and row labels are rejected as provenance. The definition gap is F15-02 below. |
| F14-04, record ordering | **Resolved** | The authority's `migration_started` is synced first, then the journal. The ordered pair plus a recheck gates the writable connection. Authority ahead of journal stays fenced; journal ahead counts as custody uncertainty. Abandonment requires that the authority never durably entered `migration_started`. |
| F14-05, mirror writer | **Resolved** | The coordinator writes through the Committer. The request identity is instance+attempt; the digest binds allocation and sealed dispositions. The mirror needs an authenticated decision positioned after the restore record. A separate `Released` phase was added. |
| F14-06, epoch | **Resolved** | M3.2 takes two-sided digests of payload, log/head and key inventory before export and after a verified stop. |
| F14-07, image removal | **Resolved** | The image is kept until durable selection or verified abandonment, "including under capacity pressure". |
| F14-08, liveness | **Resolved by stated routes** | There is a completion witness for an interrupted clean forward run (see F15-04). After selection, a revalidation failure holds the fence, with no reversal and no image reuse, and the distinct-target ordinary archive route is named. |
| F14-09, key rotation | **Resolved** | Gate B: "key rotation blocked during the fence and key/recipient mismatch on restart". |

## Targeted falsification

- **Literal precedence.** It holds for M3, M4 and the M7 table. Two literal gaps are F15-03 and F15-05. Both fail closed.
- **Custody recording interruption.**
  - Atomic write sequence: temp file, fsync, rename, directory sync.
  - Custody is registered before each destination write.
  - Partial images and other images are tracked residue.
  - A crash between the authority and journal syncs leaves the fence closed. A lost directory sync on the authority falls back to `prepared` before any writable connection.
  - Survives, except that prepared-phase anchoring is ambiguous (F15-01).
- **Stale or corrupted journal.**
  - A malformed journal or a binding mismatch closes the fence.
  - A journal ahead of the authority is custody uncertainty.
  - A journal reappearing after release is cleaned up idempotently against the release record.
  - Joint rollback of the authority to `prepared` after a write: the registry and oracle recheck catches it, because `migration_started` requires a sealed oracle. Joint rollback of the namespace and anchor remains outside supported operation under D3.
  - Survives.
- **Marker ownership, original and replacement.**
  - The selected allocation's fence is cleared only after the release record matches the measured allocation.
  - The retained original's intent and custody stay in place, which blocks another in-place replacement.
  - Exchange interruption fences both placements until selection.
  - Survives.
- **New accounting write under the fence.**
  - Coordinator-only, typed and content-free.
  - Idempotent per attempt and positioned after the restore record.
  - An interrupted append is resolved through the accepted protocol.
  - On the forward path it appends to the original log only after selection, which is consistent with the pre-selection no-append rule.
  - Ordinary archive serialization, replay and old-build handling are listed qualification items.
  - Survives as a specification. It is unevidenced (see Missing D4 evidence).
- **Reverse coverage without laundering.**
  - An ordinary archive is laundered no further than ordinary restore already accepts, given the archive ancestry check, the old-state comparison and classification of changed values.
  - Self-attested direct capture: rejected in intent, but "independent" is undefined (F15-02).

## Findings

**F15-01 (Medium, clarify before Gate B closes). The prepared-phase local anchor is ambiguous.**

D3 anchors an attempt in both the synced `prepared` journal and the custody namespace. 0.15 M3.1 persists `prepared` only in the namespace and mentions the journal projection only at `migration_started`. It says "missing expected enrollment closes the fence", but gives no expectation source during `prepared`.

If the namespace record is lost during capture, an encrypted image and the verification scratch could become unaccounted copies. Serving stays refused under 0.13, so the risk is a false completeness claim in deletion accounting.

*Repair:* one sentence. Sync a `prepared` journal projection bound to enrollment and attempt before the first custody registration or recoverable write, and treat its presence without a matching namespace record as custody uncertainty.

**F15-02 (Medium, define before Gate A closes). "Independently bound writer evidence" has no acceptance criterion.**

*Repair:* require the evidence to meet one of two conditions:
- it is authenticated under a key or channel unavailable to the code path that produced the effect; or
- it is an enumerated deterministic consequence of an authenticated log decision.

Evidence written by the same path that wrote the row never qualifies.

Also define "exact old-state comparison" as the oracle projection at or before the archive cut, compared by the qualified reader with the archive's verified content.

**F15-03 (Low). Preamble scope.**

The preamble says "An initialized instance with a pending plan … continues to refuse before migration writes". Read literally, this blocks M3 itself.

*Repair:* scope it to "until M2 selects a qualified profile". Also define an "inherited `migration_started` intent" as one not bound to an enrolled authority attempt.

**F15-04 (Low, traceability). The forward completion witness is a third route.**

D3 0.3 named only the interruption witness and the M7 recovery route after a pre-selection crash. 0.15 adds the completion witness. It is stricter than a healthy registry and answers my own F14-08.

*Repair:* record it as a D4 concretization under delegated authority, or have the owner note it.

**F15-05 (Low).** The M7.4 row should state explicitly that its post-exchange marker removal is replaced by the Released sequence. The current reading depends on the credential row.

**Editorial.**
- "Revalidate releases from that decision" (likely "Revalidation proceeds from").
- Gate A has a missing comma in "erased log text wrong oracle snapshot".

## Classification

- **Unsafe behavior:** none found that survives.
- **Explicit fail-closed holds (accepted by the text):**
  - lost selection without a completion or interruption witness;
  - revalidation failure after selection;
  - unknown phases or receipts;
  - legacy started intents;
  - zero qualified profiles.
- **Missing D4 evidence:**
  - the real capture entry point;
  - authority and journal crash ordering;
  - marker and old-build interaction;
  - faults around selection, mirror, image retirement and cleanup;
  - reverse coverage and erasure witnesses;
  - storage parity and the enforced reservation;
  - the mirror's archive and replay behavior;
  - production peer identity, settings, collation and extensions;
  - sealed-store RLS.

The role/ACL note is a partial Gate A source-version witness. It shows that `pg_read_all_stats` membership must be provisioned outside the dump, as M2 requires. It does not qualify the destination, peers or restart.

## Scope

**Examined:**
- 0.15 in full;
- my 0.14 review;
- the D3 0.3 lifecycle excerpts;
- the owner ratification;
- the role/ACL feasibility note.

**Unexamined:**
- the full 0.13 text, including the M1, M2, M5, M6, M8 and M9 bodies the table carries;
- D4 0.77, core 6.34 and evidence 1.79;
- the D3 0.3 review and disposition, including the exact N3 text;
- all code, logs and artifacts, including the `.dev/wip/i16c/r14/` digests.

D1 and D2 were not judged.