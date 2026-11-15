# UPMS D4 0.44 Backup Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; requested execution identity GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex, read-only filesystem inspection and in-memory document checks. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design and software-implementation skills applied.

This review is outside the Claude author family. It consulted earlier OpenAI-family reviews and is not blind corroboration. No repository files were written, created, renamed or deleted. This response is the review record for terminal capture.

## 1. Files, hashes and scope

Paths below are relative to `workplans/active/` unless stated otherwise.

All seven supplied hashes matched initially and at the final recheck.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_43_Backup_Repairs_Astra_Review.md` | `f4c4a377d21e96300301af1b53f52227c01fcc2abb15a84fbdd942285b35162a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` | `4cd5ca6c816eab209d13a699fb481889e7edac03eeab3787eb246d4341a1b31b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44_Change_History.md` | `f6cf6d48ea1cfc4ef79de7e00a20e014b622edf9fecc019687c6e308f57a873f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` | `546b45af317587e1a0c30c5fecb8e352ae7e53345fa55b83f38f35dc89d6c6af` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46_Change_History.md` | `893304c2a61c27c41c4e762878e9ed88adc6c2d7eebfdae34e4cdb4ee0e597a1` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_50.md` | `b31fc099e8e3c820d7de18bcd6b379aca5c5582d8bfb79605d8bb2e5534b7349` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_50_Change_History.md` | `05f7637a4097da6eef940a1e1cc7c96e033b792d4fe5ffaefaa689c224a56eec` |

The input tables in the 0.42 and 0.43 reviews supplied **36 distinct supporting-file hash bindings**; all matched. Those inventories are incorporated for unchanged supporting records. Verification of a hash does not mean every passage was reread.

The principal governing inputs were verified:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

I inspected the three change maps and their predecessor/successor differences; the affected durable schemas, idempotency, startup, restore, archive, deletion and protection contracts; BK-1 through BK-10 and affected inventory rows; profile retention bindings; core §12.7; annex R11–R12; and selected authority and tension records.

This is a documentary review. It does not qualify an implementation, provider, archive, KMS or deployment. Core 6.29 and annex 6.28 remain conditional parents; their technical review does not replace owner ratification.

## 2. SERIOUS CHALLENGE

### SC-D444-01 — High, blocking: a disposition has no consistent terminal representation across storage, startup, replay and archive closure

**Owner:** D4 recovery and request-outcome contract.

**Exact locations:** D4 §5.2 `idempotency`, line 173; §14.2, lines 616–626; §14.4 step 3, lines 669–675; §14.5 step 4, lines 698–704; §24 R-11, line 963.

The new distinction is sound: an owner’s disposition must not invent an historical `commit` or `void`. The surrounding contracts still admit only those two outcomes:

- The canonical `idempotency.outcome` enumeration is `committed | void`.
- Startup processes every operation without a decision: a committed row produces `commit`, a void row produces `void`, and otherwise steps 3–4 run.
- Restore’s existing-row branch recognizes `committed` and `void`, but not `unresolved_historical`.
- Archive closure requires a decision for every included operation, while §14.2 defines decisions exclusively as `commit` and `void`.

**Concrete counterexample:**

1. Restore finds operation O without its outcome row or decision.
2. The owner selects `--set-aside`. Section 14.4 requires an attributable disposition and an old-request receipt reporting `unresolved_historical`; O must never acquire an historical `commit` or `void`.
3. Restart the instance normally.
4. There is no conforming representation for O under the unchanged schema and startup rule:
   - storing its row as `committed` makes startup append `commit(O)`;
   - storing it as `void` makes startup append `void(O)`;
   - leaving its row absent invokes ordinary startup execution;
   - adding `unresolved_historical` requires changing the closed schema, and still leaves startup’s “otherwise” branch unreconciled.
5. Even if an implementation independently adds the intended startup exception, every future archive still includes O without a decision. The decision-closure predicate can never close over it. The archive waits until timeout and again classifies O as undecided, although its owner disposition is complete.

A later restore whose snapshot already contains the disposition also reaches an existing-row outcome that §14.4 does not handle. The instruction that a later restore “replays the dispositions” does not reconcile these conflicting branches.

**Bounded repair:** Give the existing disposition one explicit, durable terminal meaning throughout the existing machinery:

- reconcile the canonical outcome schema and receipt representation;
- recognize dispositioned historical entries before ordinary startup resolution;
- specify restoration both when the disposition is in the snapshot and when it survives only in the log;
- define archive closure over historical decisions **or committed dispositions**, without calling a disposition an historical decision;
- reconcile R-11, repeated resolution and containment clearing.

Add trajectories covering ordinary restart after each disposition choice, restoration from snapshots before and after disposition, and a subsequent quiet archive. Old-request retries must remain disposition receipts throughout.

This challenges the proposed D4 contract. It establishes no defect in D-150 or the conditional D3 parent.

## 3. Findings

### F-D444-01 — Medium, repair before acceptance: timeout during the first wait leaves the copied boundary undefined

**Exact location:** D4 §14.5 step 4, lines 698–704; evidence BK-10(b), line 376.

**Concrete counterexample:**

1. The writer reads `H = 100`.
2. O at position 100 has no decision throughout the ten-minute interval.
3. The writer never reaches “sets `P` to the highest position among `H` and those decisions.”
4. The timeout branch nevertheless requires copying through `P` and listing its undecided entries.

No value of `P` has been established. The stated deadline expresses a bound, but the algorithm does not define the archive produced on this first-wait branch. BK-10(b) exercises repeated extension under load, not this case.

**Bounded repair:** Initialize the candidate boundary before waiting, make the deadline apply to every wait and extension, and define the frozen boundary and missing-decision set at expiry. Add the single-operation/no-decision timeout case alongside continuous-load closure.

### F-D444-02 — Medium, repair before acceptance: the archive’s undecided qualifier lacks a durable inventory/replay representation

**Exact locations:** D4 §5.2 `backup_inventory`, line 181; §14.1 `archive_copy`, line 606; §14.5 lines 704, 722, 745 and 753–757; §12.6 lines 541 and 549.

Section 14.5 requires the inventory and protection statement to mark an archive “verified, with undecided entries.” That requirement is useful, but its information is absent from the specified durable representations:

- `backup_inventory` has no undecided qualifier or entry list;
- `archive_copy` carries identity, target, name, cut, state and time;
- the archive-state enumeration contains neither the qualifier nor a separate closure state.

**Concrete counterexample:**

1. Archive B is published with `undecided[]`; its live display correctly shows the qualifier.
2. Its inventory transitions to `current`.
3. The canonical inventory is subsequently lost. Restore uses an older snapshot plus the surviving recovery log.
4. B’s remote target is temporarily unreachable.
5. Replaying `archive_copy` reconstructs B’s identity, cut and ordinary state, but cannot reconstruct whether B was decision-closed.

The restored status or deletion copy listing must invent the qualifier, omit it, or report uncertainty. Only the first two outcomes would pretend to know more than the retained state supports; the third is safe but is not specified.

**Bounded repair:** Carry closure qualification in the existing inventory and its replayable log state, independently of lifecycle states such as `current` and `provider_held`. Require status, protection and deletion-copy projections to preserve it. Define an explicit unknown qualification when discovery cannot establish it. Test reconstruction while the target is unreachable.

An undecided archive remains a recoverable copy for deletion accounting; its incomplete operation history must never remove it from that accounting.

### F-D444-03 — Medium, repair before acceptance: the copied-volume negative still does not independently test provenance

**Exact location:** Evidence BK-3(iv)–(v), line 369; C-14.4-29, line 1140.

**Concrete wrong implementation:** Accept an authenticated file at the local-log path whenever its head is greatest, without checking whether it is the live writer’s surviving log.

That implementation passes the added negatives:

- BK-3(iv)’s copied-volume log is also behind the archive’s head, so the numerical head check rejects it.
- BK-3(v)’s surviving local log is behind the replica, so the same check rejects it.

The provenance safeguard can be absent while both cases pass.

**Bounded repair:** Add an authentic copied-volume log whose head equals or exceeds every other discovered head, with no independently valid replica witness. It must remain unproven. Retain the lagging-head case as a separate discriminator.

BK-3(vi) and (vii) do repair the conflicting-marker and “unknown” branches. BK-1’s removed-object stimulus, BK-5(e)’s known-retention hidden copy, and BK-10(c)’s old-request retry and fresh bulk timing are also substantive repairs.

### F-D444-04 — Low, nonblocking under the operative contracts: retained evidence wording is still inconsistent

**Exact locations:** Evidence BK-2, line 368; §8.1 item 8, line 601; C-14.5-11 and C-14.5-13, lines 1152 and 1154.

**Concrete counterexamples:**

- BK-2 still requires a recorded, restorable archive “after every crash.” A crash during the first publication has no predecessor to preserve. D4 now correctly qualifies that guarantee.
- C-14.5-11 still describes keeping a temporary copy where replacement is non-atomic, although the operative protocol uses unique names and permits direct upload on no-move targets.
- C-14.5-13 says names contain only instance and time, omitting the required archive-identity prefix.
- Section 8.1 still says probe-produced retention statements become profile bindings. An observed absence after one hour is not an account-applicable provider retention bound under profile §3.5/P-14.

**Bounded repair:** Reconcile these descriptions with the operative D4/profile contracts. Seed a prior successful archive for BK-2’s preservation assertions and separately assert the first-publication behavior. Preserve the distinction between observed visibility and a provider-stated bound.

## 4. Answers to the requested semantic questions

### Decision closure and publishing an undecided archive

For the original **100/101 trajectory**, the repair works: the decision at 101 advances the boundary beyond 100. Repeating closure for operations introduced by that advance addresses the original recursive-extension problem.

The procedure is not yet fully defined on all timeout paths, and dispositions introduce a permanently non-closing class under the current definition. Those are F-D444-01 and SC-D444-01.

Publishing an explicitly qualified archive with unresolved operations is **not inherently inconsistent with core 6.29 §12.7**. The parent expressly admits unresolved operations under restore containment. A consistent snapshot plus an honestly qualified log can support that behavior. “Verified” must describe successful archive verification without implying complete historical outcomes.

The current text expressly requires immediate status qualification, but does not close its persistence and replay obligations. F-D444-02 prevents a conclusion that the qualifier survives every status, protection and deletion-listing path.

### Disposition, idempotency, deletion and history

The revised `--reissue` correctly requires a fresh request, fresh identities, full validation, any required preview and confirmation, and a fresh bulk `execute_at`. It removes the previous direct instruction to turn the old request into success.

The repair remains incomplete because its durable terminal state is incompatible with startup and replay. D-150 does not authorize applying ordinary startup inference to an entry already classified as historically unresolved during restore.

A disposition authorizes handling uncertainty; it does not establish that the old deletion succeeded, failed or reached completion. Any newly issued deletion must retain its own lifecycle and copy accounting. Historical reads must preserve the distinction between the original unknown outcome, the later disposition and the fresh request. D1 F-31 and the existing restore-gap disclosure remain applicable after containment clears; a disposition cannot close an evidential gap.

### Reconciliation replay

The typed `attestation` subjects now carry the previously omitted target identities, scan outcomes/times, residual identities and expiry information. The original empty-listing replay counterexample is removed at the representation level.

C-14.1-15 also expressly calls for restoration from a snapshot preceding reconciliation and an interrupted scan. That is a designed evidence obligation, even though it is stated in the inventory note rather than fully incorporated into BK-5’s trajectory. It is not an executed result.

## 5. Dispositions

“Closed” means the bounded documentary counterexample is removed, not runtime qualification.

| Finding | Disposition |
| --- | --- |
| **SC-D443-01** | **Original 100/101 counterexample closed; overall acquisition repair remains open.** F-D444-01 covers first-wait timeout; SC-D444-01 covers dispositioned entries. |
| **F-D443-01** | **Closed.** Every named remote target receives a residual. Reconciliation time plus an applicable bound conservatively retains the one-hour hidden copy; expiry remains explicitly unverified. |
| **F-D443-02** | **Partially repaired; open under SC-D444-01.** Fresh-request construction and immediate retry semantics are specified, but durable outcome, startup, replay and archive closure are unreconciled. |
| **F-D443-03** | **Closed for the original reconciliation-state omission.** Typed replayable state is present. The new archive qualifier has its own representation defect, F-D444-02. |
| **F-D443-04** | **Partially repaired; open.** Most discriminating stimuli were added. Copied-log provenance remains confounded under F-D444-03; new terminal-state and timeout branches also need evidence. |
| **F-D443-05** | **Operative repair closed.** Discovery checks part digests and required parts; O/N is explicitly stimulated; the crash guarantee is qualified. BK-2 wording remains under F-D444-04. |
| **0.43 review §4 continuity disclosure** | **Closed as an operator-supplied premise.** The warning, “unknown” choice and logged restore/head/markers are explicit. This is not independent technical proof of continuity. |
| **SC-D442-01** | **Partially repaired; remains open through SC-D444-01.** Automatic inference during initial restore is prohibited; disposition integration is unfinished. |
| **F-D442-01** | **Contract repair retained, conditional on accurate testimony; evidence closure remains open through F-D444-03.** |
| **F-D442-03** | **Original reconciliation and hidden-copy counterexamples closed at the documentary level.** |
| **F-D442-04** | **Original publication and discovery counterexamples closed.** |
| **F-D442-05** | **Original mechanisms and missing-object stimulus closed.** |
| **F-D442-08** | **Remains partially open through the evidence findings above.** |
| **F-D442-02, -06, -07, -09 and -10** | **Prior bounded closures retained.** No new contradiction was established in their unchanged repairs. |
| **F629-01** | **D4/evidence use the stronger target-reconciliation proposition.** The frozen core’s T177 wording debt remains outside this revision. |

## 6. Change-map replay and inventory

Every `Was` passage occurred exactly once at its replacement step. All checks ran in memory.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.43 → 0.44 | 13 | Byte-identical |
| Evidence 1.45 → 1.46 | 18 | Byte-identical |
| Profile 0.49 → 0.50 | 3 | Byte-identical |

No unrecorded byte changes were found. The changes concern the requested repairs and affected interfaces. Profile 0.50 changes companion references and revision metadata, with no new binding.

Appendix B contains **731 unique identifiers**, with three additions and no removals: C-14.1-15, C-14.4-30 and C-14.5-26.

| Status | Count |
| --- | ---: |
| covered | 673 |
| structural | 30 |
| not-testable | 22 |
| later-slice | 3 |
| owner-blocked | 3 |
| **Total** | **731** |

These are designed-coverage classifications, not executed passes.

## 7. Fresh search for recorded tensions

Beyond consulting previous reviews, I freshly searched local `workplans/active`, `workplans/archive` and `history` by current D1/D2 identities, predecessor references, historical-outcome/command/recovery terms and finding identifiers. I inspected rename-following Git history for D1 1.22 and D2 1.11, their ratifications, D1 change map X, the core 6.25 closure ledger, D-150 and semantic history, selected Gate 0 evidence reviews, and the eighth/ninth implementation repair reviews.

Additional search-record bindings:

| File | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22_Change_History.md` | `5335d1b51f6cfaa6753f217032cdf9d393324d7cce5bd5313958a06619a3aef6` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `history/SEMANTIC_EVOLUTION.md` — repository-relative | `a4f6ad4ab41f50f7bb54a5b1b7ff82d4d32a6fb929d9e508968a54d9fa574b17` |

The inspected entries and their limits were:

- **SC-I2-01 / D-150:** Astra’s startup challenge, Claude’s record attributing the owner’s direction, and the historical ratification account distinguish ordinary startup from restore. They do not supply the missing disposition branch.
- **TE-R20, R-03, R64-04 and F62-07:** the Astra closure ledger records closure under its bound historical semantics, recovery-closure and synchronous-copy contracts. Those entries do not establish closure for the new optional-backup/disposition machinery.
- **F-G0-33 / F-G0-37:** Codex’s reviews record the missing summary-failure stimulus, its repair, the subsequent containment-response finding, and its specification repair. D2 1.11 §3.4 remains applicable to restored summaries; no new contradiction in that rule was found.
- **D1 map X:** Claude records R-17/TE-R12, TE-R13/R-09, R-18, F-A39-01 and D1-F1 as applicable predecessors whose boundaries the revision preserves. The map expressly distinguishes neutrality checks as evidence from enforcement. These entries concern D1 1.22’s authorship refinement, not authority to infer historical request outcomes.
- **F-I9-01 / F-I10-01:** implementation reviews record concurrent publication loss, its bounded repair, and a remaining nonblocking startup reauthorization interruption. Their applicability remains limited to the reviewed implementation; they are not backup qualification.
- **F-D122-01 / F625-01:** ratification records retain the historical-label and unit-cell editorial debts. This review does not close them.

Asserters above are attributed from record contents, not authenticated from filesystem accounts.

The native GitHub issue query failed with `error connecting to api.github.com`; no relevant connected issue tool was available. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The PEM discovery root is absent.

Within this bounded search, I found **no new unraised contradiction in accepted D1 1.22 or D2 1.11**. The new findings concern D4 concretization and evidence.

## 8. Decision and disclosures

**NO-PASS for D4 0.44 with evidence 1.46 and profile 0.50, conditional on core 6.29 and annex 6.28.**

The decisive counterexample is an owner-dispositioned operation followed by ordinary restart and another archive: its required historical-unknown outcome has no consistent representation in the schema, startup/replay branches or archive-closure predicate. Parent ratification would not remove this conflict.

**Material findings:** SC-D444-01 and F-D444-01 through F-D444-04. Materiality was assessed against truthful historical outcomes, recovery continuity, archive qualification, deletion accounting and evidence discrimination.

**Realized results:** I produced hash comparisons, exact change-map replay results and inventory counts. I reviewed documentary reports of earlier implementation findings, not their underlying runtime results. I produced, ran or reviewed no realized UPMS backup/restore, provider-retention, purge, cryptographic or performance experiment. This record is documentary evidence for an authority decision.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and considered the stated counterexample trajectories. I executed no product variants, parameter search or held-out evaluation. Earlier authors’ full selection histories were not reconstructed.

**Authority and persistence:** This response is designated for capture as the new review record. It neither ratifies candidates nor passes Gate 0 or qualifies deployment. Memory supplied review-format guidance only; substantive findings rely on currently inspected records.

