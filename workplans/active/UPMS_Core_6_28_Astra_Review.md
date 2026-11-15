# UPMS Core 6.28 Review (Astra)

**Reviewer / asserter:** Codex, OpenAI model family. GPT-6 Astra (`gpt-6-astra`) is the requested execution identity; the serving backend was not independently attested.  
**Harness:** Codex; read-only shell and filesystem inspection; no subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version` override found. Software-design skill applied.

This review is outside the Claude author family. It shares a model family with earlier Codex reviews and consulted those reviews; it is not blind corroboration. No repository files were written or changed.

## 1. Files, hashes and authority

Paths below are relative to `workplans/active/`.

All eight supplied hashes matched. All 26 hash entries in the previous review’s input tables also matched. These represent **31 distinct files**, checked again at completion. Hash verification does not imply full substantive rereading.

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_Core_6_27_Astra_Review.md` | `90708919ec7a894aa82b4ed535457e89cf8c4547a862ea8a51586a0d84f62e63` |
| `UPMS_Architecture_Manual_Review_Candidate_6_27.md` | `6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28.md` | `1f193ff5ae8cb3caf8ff0d118057b668dd638b362c52de8795b62d8440f6bbc0` |
| `UPMS_Architecture_Manual_Candidate_6_28_Change_History.md` | `7cfe397d70230cccff399b38ef72338bdaabc3b608cad51a0d568ac027fd1932` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Architecture_Manual_Candidate_6_28_Annex_Retrieval_Scale_Change_History.md` | `0c6c4ccd57aba85d68e79d35cc60c1da02636fd6663c24343d5a928b7966691c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |
| `UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` |

The previous review’s hash-bound input inventory is incorporated for the unchanged supporting records. In particular, I verified and consulted:

| Authority / consumer | Verified SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` |

The ratification records establish D1 1.22, D2 1.11, core/annex 6.26 and D4 0.41/evidence 1.43 as the relevant accepted texts. Stale parent references in frozen manuals do not override those records. D-163/D-164 authorize the optional-backup direction, not acceptance of this candidate.

## 2. SERIOUS CHALLENGE

**SC628-01 — D3: locality does not establish processor eligibility after a lost revocation.**

The repair removes the original remote-processor trajectory, but its assertion that narrowing to local processors prevents submission to *any* removed processor is false. The explicit index-rebuild exception exposes the remaining case.

This challenges the proposed containment contract, not optional backup itself or the accepted D1/D2 formulation.

## 3. Findings

### SC628-01 — High, blocking: a revoked local processor survives the containment rule

**Location:** core §12.7, lines 1296–1299; T176, line 1624. Relevant contracts: §7.4, line 704; retrieval annex R12 item 2, line 174; A.38 disposition of SC627-01.

**Concrete counterexample:**

1. Archive A contains scope S’s configuration permitting local embedding processor L. Derived indexes are omitted, as §12.7 permits.
2. After A, the owner removes L from S’s eligible processors. The recovery log records the narrowing.
3. The machine and newer log are lost.
4. A is restored; the owner acknowledges the unproven interval but has not reviewed S.
5. Eligibility is narrowed to local processors. L remains in that set.
6. The restore rebuilds the similarity index using L, relying on the explicit index-rebuild exception and the statement that rebuilding components keep running.

L receives content despite its lost removal. Local models and embedding services are still processors under §7.4; there is no rule making their eligibility irrevocable.

There is also an ambiguity between suspending component roles that send content to processors and permitting rebuilding components to continue. If the former prohibits this rebuild, the exception needs to say so. If the latter permits it, T176’s “removed processor receives nothing” assertion fails.

**Bounded repair:** Before a scope’s recorded restore review, permit deterministic rebuilding inside the core but prohibit processor invocations based solely on restored eligibility—even for local processors. A processor-dependent rebuild can wait while fidelity/E0 service continues with the missing tier disclosed. Alternatively, require an explicit restore-review revision approving the exact processor binding before that rebuild.

Extend T176 with **both local and nonlocal revoked processors**, with indexes absent from the archive. The local case must not pass merely because no network transmission occurred. Do not replace this with a new policy that silently exempts local processors from §7.4.

### F628-02 — Medium, evidence obligation: T177 does not exercise loss of the copy inventory

**Location:** core §12.7, lines 1305–1311; T177, line 1625; §12.4, lines 1203–1204. D4 consumer: §12.6, lines 509–513.

**Concrete counterexample to test sufficiency:**

1. Archive A contains X and the then-current backup configuration.
2. UPMS subsequently adds target B and writes another archive containing X there.
3. The machine and newer configuration/copy records are lost.
4. The owner restores A and deletes X.
5. Cleanup finishes for every target known to A. B’s archive still holds X.

An implementation that treats an empty *restored* inventory as complete can pass the present T177 while falsely reporting `managed_complete`. B was written by UPMS; the standing warning about copies made outside UPMS’s targets does not adequately describe this case.

The existing requirement to account for **every copy UPMS wrote** already forbids that result. Consequently, this is a missing discriminator and concretization obligation, **not a demonstrated contradiction in the state definitions**.

**Bounded repair:** Add this trajectory to T177 or its D4 evidence realization. Lost inventory/configuration history must remain explicit uncertainty and prevent either completion state until the affected copy coverage is reconciled or appropriately attested. A conservative unresolved-copy entry is sufficient; no registry of unknowable copies is required.

### F628-03 — Low: T178 omits the online-replica exception

**Location:** core §12.7, line 1275, versus T178, line 1626.

**Concrete counterexample:** An instance has a healthy, synchronized online replica, archives disabled, and no failed archive attempt. The operative warning rule does not require a warning for lacking an archive. T178 nevertheless requires one whenever “no verified off-machine archive exists.”

**Bounded repair:** Make T178’s first condition identical to §12.7: **no online replica is enabled and no verified off-machine archive exists**. Add the healthy online-only deployment as a negative control.

This does not reopen the original first-failed-upload defect: that failure is now covered.

### F628-04 — Low, editorial: the revision summary misstates the annex’s scope

**Location:** core §1, line 14; A.38.3’s replacement text.

**Concrete counterexample:** An acknowledged unproven restore reaches E0 under containment. Annex R12 and T156 now expressly admit it, whereas §1 says “retrieval annex 6.28 and tests T04 and T13 are scoped to proven restores.”

**Bounded repair:** Say that T04/T13’s preservation guarantees are scoped to proven restores, while R12/T156 distinguish proven recovery from acknowledged, contained unproven recovery.

## 4. Assessment of the repairs

| Previous finding | Disposition |
| --- | --- |
| **SC627-01** | **Partially repaired; remains open through SC628-01.** Session termination, non-grant entitlements, administrator/chair roles, agent principals, disclosure-capable components and recorded scope review are now addressed. Local processor revocation remains unsound. |
| **SC627-02** | **Original counterexample repaired.** A surviving manually copied archive prevents `complete` absent the owner’s attestation. F628-02 identifies an additional inventory-loss evidence obligation. |
| **SC627-03** | **Repaired at the documentary contract level.** R12/T156 admit acknowledged contained recovery; T04/T13 conditionalize preservation guarantees; disabled replicas cannot prove subsequent latestness. This does not establish the adequacy of containment itself. |
| **F627-04** | **Original counterexample repaired.** A first failed upload warns; latest failure and last success are distinguished; owner-declared copies are separate; the schedule is an attempt cadence. F628-03 remains a test-wording mismatch. |

### Containment, useful work and restoration

The revised enumeration substantially improves containment across Slice 1a-core and later roles. “Every authority other than the tenant owner’s own” covers implicit entitlements as well as grants; the examples expressly include oversight and review-chair authority.

The owner can use direct fidelity/E0 reads under ordinary remaining access checks. Missing retrieval tiers can be reported unavailable under R12. This provides useful service without requiring model processing. Agent sessions require scope review first.

The restore-review rule requires a recorded revision citing the restore before suspended authority returns; unreviewed scopes remain contained. It supplies an exit route without automatically restoring all archived authority. Existing administrator restrictions, sealing, conflict checks and current identity-provider requirements still apply. Review is not permission to bypass them.

Logging, committing, purging and deterministic rebuilding can continue under the stated exceptions. Purge can remove or withhold affected representations without requiring immediate model regeneration. The processor-dependent rebuild boundary needs SC628-01’s repair.

D-150’s unresolved-operation containment remains separate: acknowledging an unproven interval or confirming scope configuration does not establish an unresolved operation’s outcome. D4 must preserve its `restore_unresolved` rules rather than treat restore review as permission to clear that condition.

### Deletion truth and consumers

The new state distinction resolves the original manual-copy problem:

- `purged_live` still requires live-surface cleanup.
- `managed_complete` accounts for managed copies while warning about outside copies.
- `complete` requires the additional archive-copy assurance.

Provider-policy expiry is expressly unverified; owner attestation is distinct from verified removal. Those evidence bases must remain visible rather than becoming an assertion of observed physical erasure. An unknown provider-retention bound does not silently expire.

Annex R11 lists the new state without claiming cryptographic erasure. Core invariant **D2** still requires per-surface evidence and disclosure of external releases and retained exceptions. **DL2** remains intact: lifetime tombstones and completion evidence must not retain deleted payload.

Accepted D4 0.41 has the old lifecycle and backup-status fields. It therefore needs a successor specifying `managed_complete`, attestation, copy-exit evidence and restored-inventory uncertainty before implementing this candidate. Its existing online-secondary deployment remains a supported conservative configuration; it does not already realize optional backup.

### Other requested points

Unattended archive creation without holding the reading secret is now architecturally coherent. The public-key wrapping example establishes a possible mechanism, not a qualified format or key-management implementation.

Configuration, restore, acknowledgment and restore review now have owner-only authority. Automatic creation has an explicit backup component role bound to owner configuration.

Recovery-key custodians are explicitly inside the trusted-operator boundary. Restored in-product sealed access still follows the anonymous-review annex; archive custody does not confer an ordinary administrator API right to sealed attribution.

A.38 correctly retracts the blanket claim that D2 is inapplicable. D2 §3.4’s covering/version conditions remain enforced through R6/R12, and §5 item 2’s filter-first requirement remains relevant through R5. No new numerical-method defect was established.

## 5. Scope and exact replay

The change histories replay exactly, using sequential in-memory replacements:

| Replay | Replacements | Result |
| --- | ---: | --- |
| A.37: core 6.26 → 6.27 | 22 | Byte-identical to supplied 6.27 |
| A.38: core 6.27 → 6.28 | 26 | Byte-identical to supplied 6.28 |
| A.38R: annex 6.26 → 6.28 | 5 | Byte-identical to supplied annex 6.28 |

Every `Was` passage occurred exactly once at its application point. Therefore A.37 followed by A.38 reproduces core 6.28 exactly, with no unlisted byte changes. The changed passages concern backup, restoration, deletion, their authority and status surfaces, tests and revision metadata; no unrelated semantic edit was found.

Exact replay establishes change provenance. It does not validate the assertions in the replacement text.

## 6. Recorded-tension search beyond the previous review

I freshly searched local `workplans/active`, `workplans/archive` and `history` by current and predecessor D1/D2 identities, F-31/F-46, summary and eligibility clauses, restore/deletion terminology, and R-14, F62-07, R64-04 and U1–U3. I inspected relevant original review passages, the 6.25 closure ledger, current ratifications, A.37, A.38 and A.38R. Rename-following Git history was inspected for D1 1.22 and D2 1.11.

The native GitHub issue query failed with `error connecting to api.github.com`; no suitable connected GitHub issue tool was available. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The project PEM root is absent, consistent with `AGENTS.md`.

| Binding and recorded asserters | Entries inspected | Assessment for this revision |
| --- | --- | --- |
| **R-14**, restrictive-control recovery; Claude Opus 5.5’s 6.1 review, Claude Fable 5.1’s 6.2 review, Codex 6.4, Astra’s 6.25 ledger | Raised; repaired with residual; partial/open; subsequently recorded closed under synchronous recovery | A.38, by Claude Opus 5.5, makes closure conditional and proposes containment for unproven recovery. SC628-01 prevents accepting that replacement as complete. |
| **F62-07**, latestness and silent loss, bearing on D1 F-31 | Fable raises the two trajectories; Codex records partial/open; Astra’s ledger records closed | D-163 changes the durability premise. Interval disclosure and the revised proof distinction are coherent; containment retains the stated blocker. |
| **R64-04**, payload erasure, recovery dependencies and outage | Codex records a required concretization/evidence finding, not architectural impossibility; the ledger records closed; A.38 marks applicable to added archive surfaces | No upstream D1/D2 defect established. F628-02 extends the concrete copy-coverage discriminator. |
| **U1–U3** | Codex 6.4 records partial repair/unexecuted proof; the 6.25 ledger records closed; A.38 distinguishes proven and unproven recovery | The revised conditional reading is appropriate. Sealed/canonical consistency remains mandatory in both branches. |
| **A.37/A.38 D2 applicability**, Claude Opus 5.5 | A.37: inapplicable; A.38: applicable and preserved | The correction is supported by D2 §3.4 and §5 item 2. |
| **F625-01 / F-D122-01** | Ratification records carry the unit-cell and historical-label editorial debts | Neither defeats these repairs; neither is closed here. |

These are attributed documentary entries, not authenticated identities inferred from Git accounts. Historical dispositions were not rewritten. No additional contradiction in accepted D1 1.22 or D2 1.11 was established within this search’s coverage.

## 7. Decision and disclosures

**NO-PASS for core 6.28 with retrieval annex 6.28 as the successor of core 6.26 with annex 6.26.**

The blocking counterexample is specific: a **local processor revoked after the archive can receive restored content during the permitted index rebuild before scope review**. Local placement does not prove eligibility, and the component-suspension/rebuild clauses do not resolve that conflict.

Most repairs should be retained. Repair SC628-01, reconcile the two wording findings, and carry the inventory-loss discriminator into D4/evidence without editing the frozen candidates in place.

- **Material findings:** SC628-01 and F628-02–F628-04. No new scientific result or numerical-method defect was established.
- **Realized results:** I produced hash-verification and exact textual-replay results. I did not run or review realized UPMS restore, deletion, cloud-provider, cryptographic or benchmark results. This is documentary review evidence for a possible authority decision, not runtime qualification.
- **Variants:** I compared three core texts—6.26, 6.27 and 6.28—and two retrieval annex texts—6.26 and 6.28. I evaluated hypothetical failure trajectories, not empirical model or parameter variants. No held-out data was used, and earlier authors’ complete selection histories were not reconstructed.
- **Inspectability:** A.37/A.38 identify backup records, readers and routine questions; the protection statement is marked within the requested deliverable. This review accepts no additional product surface or policy.
- **Authority:** Core/annex 6.26 remain accepted-current. This review is neither owner ratification nor Gate 0 passage.

