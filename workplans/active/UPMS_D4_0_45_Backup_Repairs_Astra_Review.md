# UPMS D4 0.45 Backup Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; requested model GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex, read-only shell inspection and Python checks performed in memory. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific override. Software-design and software-implementation skills applied.

This review is outside the Claude author family. Earlier OpenAI-family reviews were consulted; this is not blind corroboration. No files were written, created, renamed or deleted. This response is the review record for terminal capture.

## 1. Files, hashes and scope

Paths are relative to `workplans/active/` unless stated otherwise. All seven supplied hashes matched initially and at the final recheck.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_44_Backup_Repairs_Astra_Review.md` | `f482aa5b8c87da037895156b5942de507389eb1c4e4d0a474cf9e37583ebfbc6` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45.md` | `7c0d18cad0c40e6a099f87965ab1a1ad3f95b8292dbc4e4080f2ba63ed380eb4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_45_Change_History.md` | `53ed76e5d94a39b30b5ba17b18fc6d2f198dcfb5521dc41c7b348da77bd6ed64` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47.md` | `c8933ffdccc5a3bf3d06cd573156c16e38feb535106831197a815a7072198124` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_47_Change_History.md` | `9e8722fdc8f45b75192c43918f09fe063776456b9138d761a5acddfafaec7737` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_51.md` | `fb38d6dd6daf92b6306b3d42aeeff2d3e218934b35368b916f8defbfbeb9788b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_51_Change_History.md` | `c2cbc69aaf00b36b08ae3b3f9b02893a9cf3dc4fb3f15ebff427e024696a6bac` |

The three preceding backup reviews supplied **45 distinct existing-file hash bindings**. All matched, including at final verification. Their inventories are incorporated for unchanged supporting records; hash verification does not imply rereading every passage.

Principal semantic inputs:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

An additional inspected review, `UPMS_D1_1_22_Astra_Review.md`, matched `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28`.

The review covers the three change maps, affected schemas and consumers, result records, request replay, startup, restore, archive closure, inventory reconstruction, deletion accounting, history disclosure and the revised evidence trajectories. Core 6.29 and annex 6.28 are conditional parents. This review neither ratifies them nor qualifies an implementation.

## 2. SERIOUS CHALLENGE

### SC-D445-01 — High, blocking: the resolution call’s own request binding is lost when disposition becomes only a decision

**Owner:** D4 disposition persistence and replay.

**Exact locations:** D4 §5.2, line 173; §6.2, lines 204–208; §14.1, lines 595, 609 and 613; §14.2, lines 617–623; §14.4, lines 670–677. Evidence BK-10(c), (e), (f), line 376.

The new decision correctly resolves the **old operation**. It does not specify recovery of the **owner’s resolution request**, which §14.4 expressly gives its own request identity.

In 0.44, a disposition was an `attestation` operation entry. It therefore received §14.1’s request binding: principal, keyed request and argument digests, and allocated identities. In 0.45:

- the `disposition` attestation subject is removed;
- a disposition is exclusively a decision entry;
- mandatory request binding applies to operation entries;
- the disposition replay branch reconstructs the old request’s row;
- no branch reconstructs the resolution request’s separate binding and result.

The old operation’s binding cannot stand for both requests.

**Concrete counterexample:**

1. A restored state contains two unresolved entries, O1 and O2.
2. The owner submits resolution request R to set aside O1. Its canonical result and idempotency row are stored under §6.2. The log records `disposition(O1)`.
3. Restore a snapshot preceding R, using the surviving log containing that disposition.
4. The specified replay reconstructs O1’s `dispositioned` row and receipt. R’s canonical row is absent from the snapshot, and the specified decision record/replay supplies no separate request binding for recreating it.
5. Submit R again, now with O2 as its logical target.

Section 6.2 requires `idempotency_conflict`. Following the prescribed reconstruction leaves R unknown to the canonical idempotency check, allowing O2 to be dispositioned instead. Merely repeating resolution of O1 returns its first disposition and therefore does **not** expose this defect.

There is a related protocol gap: §14.2’s ordinary acknowledgement rule requires the mutating request’s `commit` decision, while the new record decides O1 without specifying how R itself becomes durably acknowledged. An implementation can repair these omissions, but the stable persistence and replay contract must specify that repair.

**Bounded repair:** Retain `disposition` as the old entry’s nonhistorical decision, and define the resolution request’s own durable request binding, terminal result/receipt and acknowledgement boundary. Specify recovery of both identities:

- O1 retains `dispositioned`, never historical success;
- R retains its own original result and argument-conflict behavior.

This can be carried by an explicitly defined extension of the existing disposition record; a new registry is unnecessary. State the transaction and replay rules, including result-record identity and the existing missing-result fallback.

Extend BK-10 with a snapshot preceding R, then retry R with identical arguments and with a different target or choice. Check R separately from O1 and from any reissued successor. Include interruption across the resolution’s canonical/log durability boundary.

This challenges the proposed D4 concretization. It establishes no defect in D-150 or the conditional D3 parent.

## 3. Other findings

### F-D445-01 — Medium, blocking: `unknown` closure cannot be serialized on a later archive transition

**Owner:** D4 archive inventory/recovery-log contract.

**Exact locations:** D4 §5.2, line 181; §14.1 `archive_copy`, line 607; §14.5, lines 747 and 763. Evidence BK-5(f), line 371, and C-14.5-27, line 1170.

The inventory now correctly permits `closed`, `undecided` and `unknown`. The `archive_copy` schema permits only `closed` or `undecided` with positions. Meanwhile, every archive failure and removal must produce an `archive_copy` entry.

**Concrete counterexample:**

1. Run BK-5(f)’s legacy branch: restore an older snapshot with a surviving archive record that predates closure recording.
2. B’s target is unreachable, so its inventory closure is correctly reconstructed as `unknown`.
3. Attempt a managed removal of B; the unreachable target makes it fail.
4. Section 14.5 requires recording that failure in the inventory and an `archive_copy` entry.

The new log entry cannot faithfully encode B’s closure. Writing `closed` invents completeness; writing `undecided` invents knowledge of missing decisions; omitting the required closure or log entry violates the specified representation.

**Bounded repair:** Admit `unknown` in `archive_copy`, with the same meaning as the inventory field, and preserve it across lifecycle transitions until actual evidence establishes a stronger value. Reconcile C-14.5-27 with the operative schema.

Extend BK-5(f) through a failed operation on B and a second restoration from the resulting log. Closure must remain `unknown`, and B must remain in deletion accounting.

## 4. Repair checks and semantic interactions

### Original disposition trajectories

The original SC-D444-01 counterexample is removed **for the old request**:

- `dispositioned` is admitted by the canonical schema.
- Startup recognizes a disposition decision and executes nothing for that old operation.
- A `dispositioned` row without its decision causes startup to append the disposition.
- Restore recognizes both the logged decision and a snapshot’s dispositioned row.
- A quiet archive counts the disposition as a decision and can close.
- R-11 now distinguishes a disposition from a historical outcome.

BK-10(e)–(f) expressly stimulate these paths. SC-D445-01 concerns the separately identified resolution request, which those assertions do not cover.

### Result records and receipts

Section 6.2’s protected result-record mechanism can hold a disposition receipt. The new outcome does not inherently require a different result-storage system. The old request must continue returning its historical-unknown receipt; a missing result record must use §14.4’s receipt fallback.

That compatibility does not recover the resolution call’s separate request binding. Both request identities must survive independently.

### Deletion status

A disposition does not establish that the old deletion reached `serving_blocked`, `purged_live`, `managed_complete` or `complete`. The explicit “apply nothing” rule prevents manufacturing its deletion effect.

A reissued deletion is a fresh request with fresh allocated identities, validation, preview/confirmation and, for bulk deletion, a fresh delay. Its lifecycle and copy accounting belong to that successor. Completion of the successor cannot retrospectively establish the old deletion’s outcome.

No additional contradiction was established in these lifecycle rules. The evidence’s old-request retry assertions should remain distinct from the resolution-request assertions required by SC-D445-01.

### History, coverage and D-150

A recovery-log decision is not a coordination decision under §12.1. Adding `disposition` therefore does not extend the accepted coordination `decision_kind` enumeration.

Likewise, decision closure is not historical completeness. D1 1.22 F-31 and D4 §14.4 step 4 continue to require interval disclosure where restored history may be incomplete. Clearing containment or publishing a decision-closed archive cannot erase that disclosure or turn a later disposition into what was held earlier.

D-150 concerns an ordinary-startup entry with **no decision, no canonical row and failing preconditions**. A dispositioned entry falls outside that premise. The new startup branches preserve this distinction.

### Timeout, provenance and wording

The single-operation timeout is now defined: `P = H` precedes waiting, one deadline covers every wait and extension, and expiry freezes P and computes missing decisions within that prefix. BK-10(d) independently stimulates the original first-wait counterexample.

BK-3(viii) removes the provenance confound: the authentic copied-volume log passes the numerical head comparison but still must remain unproven.

BK-2 now separates first publication from preservation of a seeded predecessor. C-14.5-11, C-14.5-13 and open item 8 agree with the operative publication, naming and provider-retention contracts.

## 5. Dispositions

“Closed” below means the bounded documentary counterexample is removed, not that runtime behavior has been qualified.

| Finding | Disposition |
| --- | --- |
| **SC-D444-01** | **Original counterexample closed.** Old-request schema, startup, restore and quiet-archive closure agree. Acceptance remains blocked by the newly exposed resolution-request gap, SC-D445-01. |
| **F-D444-01** | **Closed.** Defined initial boundary, single deadline and BK-10(d). |
| **F-D444-02** | **Original reconstruction case repaired; overall field integration remains open.** Known closure survives replay and absent information becomes `unknown`; later serialization of that unknown state fails under F-D445-01. |
| **F-D444-03** | **Closed.** BK-3(viii) independently discriminates provenance from greatest-head selection. |
| **F-D444-04** | **Closed.** Seeded publication, first-publication assertions, naming, move behavior and retention wording are reconciled. |
| **SC-D443-01** | **Original acquisition counterexamples closed.** The 100/101 extension, first-wait timeout and disposition closure now have defined behavior. |
| **F-D443-02 / SC-D442-01** | **Original historical-inference and old-request outcome defects repaired.** Overall resolution/reissue acceptance remains open under SC-D445-01. |
| **F-D443-04 / F-D442-08** | **The previously identified missing stimuli are repaired.** Evidence for the two new counterexamples remains required. |
| **F-D442-01** | **Prior provenance counterexample closed in the evidence design.** Replica continuity still depends on the explicitly disclosed operator testimony. |
| **F-D443-01, -03, -05; F-D442-02 through -07, -09 and -10** | **Prior bounded closures retained**, subject to the separately identified new archive-field defect. |
| **F629-01** | **Unchanged external debt.** D4/evidence retain the stronger target-reconciliation rule; core T177’s frozen wording awaits its own revision. |
| **F-D122-01 / F625-01** | **Unchanged nonblocking editorial debts** retained by their owner records; not closed here. |

## 6. Change maps and inventory

Every `Was` passage occurred exactly once at its replacement step. Sequential application reproduced each successor byte for byte.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.44 → 0.45 | 16 | Byte-identical |
| Evidence 1.46 → 1.47 | 19 | Byte-identical |
| Profile 0.50 → 0.51 | 3 | Byte-identical |

No unrecorded byte changes were found. Profile 0.51 changes revision metadata and companion references without changing a binding. The D4 and evidence edits remain within the stated repair subjects; the findings concern incomplete semantic consequences of those edits.

Appendix B contains **734 unique clause identifiers**:

| Classification | Count |
| --- | ---: |
| covered | 676 |
| structural | 30 |
| not-testable | 22 |
| later-slice | 3 |
| owner-blocked | 3 |
| **Total** | **734** |

These are designed-coverage classifications, not executed passes. In particular, C-14.5-27’s statement that `unknown` is durable in `archive_copy` exceeds the operative enumeration.

## 7. Fresh search for recorded tensions

Beyond the preceding backup reviews, I freshly searched local `workplans/active/`, `workplans/archive/` and `history/` using current D1/D2 identities, predecessor references, F-31, historical-outcome and restore terms, and relevant finding identifiers. I inspected rename-following Git history for D1 1.22 and D2 1.11, their ratifications, D1 change map X, the core 6.25 closure ledger, D-150, semantic history and selected original review entries.

The inspected records report:

- **TE-R20 and R-03:** the Astra closure ledger records closure under retained-evidence and versioned historical-read semantics, including D1 F-31. That historical closure does not establish completeness after a new restore.
- **R64-04 and F62-07:** the ledger records closure under log erasure, render-dependency disclosure and synchronous-copy acknowledgement. Those bindings do not qualify the new disposition representation.
- **SC-I2-01:** Astra records the startup/restore contradiction. Claude’s D-150 record attributes the distinction to the owner; semantic history records the subsequent D4 0.38/evidence 1.40 ratification. Its applicability is the no-decision/no-row, failed-precondition case.
- **F-G0-33 and F-G0-37:** the original Codex reviews record the missing summary-failure stimulus, its repair, the separate missing post-detection response, and its specification repair. D2 1.11 §3.4’s safe summary-failure behavior remains applicable after restore.
- **D1 map X:** Claude records R-17/TE-R12, TE-R13/R-09, R-18, F-A39-01 and D1-F1 as applicable precedents whose boundaries the revision preserves. These concern authorship, confidentiality and neutrality; they supply no authority to infer historical operation outcomes.
- **F-D122-01 and F625-01:** the reviews and ratifications retain their editorial-debt dispositions.

These are the records’ stated statuses and applicability, not fresh closure decisions by this review. Asserter identities come from document contents, not filesystem ownership.

No relevant connected GitHub issue tool was available. A native `gh issue list` attempt failed with `error connecting to api.github.com`. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The PEM discovery root is absent.

Within this bounded search, I found **no new unraised contradiction in accepted D1 1.22 or D2 1.11**. The findings above concern D4 persistence/replay and its evidence.

## 8. Decision and disclosures

**NO-PASS for D4 0.45 with evidence 1.47 and profile 0.51, conditional on core 6.29 and annex 6.28.**

The decisive counterexample is restoration before an owner’s resolution request: the prescribed replay recovers the old operation’s disposition but lacks the resolution request’s separate binding, allowing reuse of that request identity with changed arguments instead of `idempotency_conflict`. Independently, an archive with correctly reconstructed `unknown` closure cannot serialize a later required failure transition.

**Material findings:** SC-D445-01 and F-D445-01. Materiality was assessed against request identity, durable recovery, truthful historical outcomes and archive/deletion accounting.

**Realized results:** I produced hash comparisons, exact change-map replay results and inventory counts. I reviewed documentary reports of earlier findings, not their underlying runtime results. I produced, ran or reviewed no realized UPMS backup/restore, provider-retention, purge, cryptographic or performance experiment. This record is documentary gate evidence; implementation behavior remains unexamined.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and evaluated the stated counterexample branches. No executable product variants, parameter search or held-out evaluation were run. Earlier authors’ complete selection histories were not reconstructed.

**Authority and persistence:** This response is designated for capture as the review record. It does not ratify candidates, pass Gate 0 or qualify deployment. Memory supplied review-format and authority-boundary guidance only; substantive findings use currently inspected repository records. No product retention or projection change was made.

