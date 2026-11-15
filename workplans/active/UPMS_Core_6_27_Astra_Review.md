# UPMS Core 6.27 Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; GPT-6 Astra (`gpt-6-astra`) is the requested execution identity. The serving backend was not independently attested.  
**Harness:** Codex, read-only filesystem and shell inspection. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version` override found. Software-design skill applied.

This is outside the Claude author family, but shares a model family with earlier Codex reviews. Historical reviews were consulted, so this is not blind corroboration. It is a documentary architecture review, not owner ratification, implementation qualification or Gate 0 acceptance.

## 1. Input identities and coverage

Paths below are relative to `workplans/active/`, except `AGENTS.md`.

### Supplied package

All 14 hashes matched at intake and again at completion.

| File | Observed SHA-256 | Match |
| --- | --- | --- |
| `AGENTS.md` | `0e5567ccc96524fc9467104c8542fad9df790aac12bf2075c369fbdf7465acce` | Yes |
| `UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md` | `ebbd352704fc7a8eab8d7e6821ee55521e429c19bc4ae416d7cdc2e917b36d49` | Yes |
| `UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Yes |
| `UPMS_Architecture_Manual_Review_Candidate_6_27.md` | `6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e` | Yes |
| `UPMS_Architecture_Manual_Candidate_6_27_Change_History.md` | `3df9127d498d767bc24b9b7c6827cb57ef2d6e825a72210bbd387c525c912f08` | Yes |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Yes |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Yes |
| `UPMS_Owner_Decisions_6_2_Review_2026-11-03.md` | `e47594521218b5124b6d9914b6cc3c988520af29edaf1a4466d8ea7cf433a485` | Yes |
| `UPMS_Owner_Decisions_6_4_Review_2026-11-04.md` | `20144a3a92753313d1163378c3bdf338509a0910962bdb44fd38f458104c9671` | Yes |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` | Yes |
| `UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` | Yes |
| `UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md` | `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e` | Yes |
| `UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Yes |

### Additional authority and historical records

| File | Observed SHA-256 | Verification |
| --- | --- | --- |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` | Additional binding inspected |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Additional binding inspected |
| `UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` | `a0ff572a229ddc791dfd0d0677124aa1af5cd6eaee12c6235a93858c1bac9bef` | Additional binding inspected |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` | Matches ratification |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` | Matches ratification |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` | Matches core ratification’s reference |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` | Matches D1 ratification |
| `UPMS_Candidate_6_1_Same_Family_Review.md` | `f1ff9606f256f60a39394d7eb6e0485f0d137f1cda740fffb81fdcbe2d942592` | Historical excerpts hashed |
| `UPMS_Candidate_6_2_Same_Family_Review.md` | `255bf6a844f8b17caaf39eed531156d1aa600efcb2dbbdb9a16b2909a24742b9` | Historical excerpts hashed |
| `UPMS_Candidate_6_4_Independent_Review.md` | `82941db24d9213921e03b6732d4101d4a58984891bd109d6da53fc4de645d5b6` | Matches D-79–D-85 record |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | Delegation inspected |
| `UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md` | `e6e792208ed0172e746f8980e58864549239e3e7d0c5426028c42b5d3ac82c61` | D-139 excerpt inspected |
| `history/SEMANTIC_EVOLUTION.md` — repository-relative | `a4f6ad4ab41f50f7bb54a5b1b7ff82d4d32a6fb929d9e508968a54d9fa574b17` | Historical search; not authority |

**Reading boundary.** I inspected the complete change set and replayed A.37, read §12.7 and the surrounding deletion/recovery contracts, and followed relevant authorization, processor, sealing, invariant, test and deployment clauses. I read the anonymous-review contract and relevant acceptance clauses; retrieval-annex reading concentrated on eligibility, publication, R11–R12 and recovery tests. D1/D2 were searched throughout, with substantive reading of F-31, inspectability and coverage requirements, and D2’s pruning, exact-route, eligibility and ordering conditions.

I did **not** reread every unchanged chapter of either core, the complete D1/D2 formulations, every historical review or the complete D4/evidence pair. The checking, Slice 4 and mathematics annexes were not independently re-reviewed. No implementation, cloud account, archive, KMS deployment, original owner conversation or runtime recovery result was inspected. Provider research in the decision record was not independently verified; no product-specific retention claim is relied on here.

No file-writing command was run. Git tracking state changed during the review: the new package ceased being untracked and final HEAD was `ca4918e7bc4dc350ac536cad6a363e827dc94afc`. All supplied bytes still matched. This verdict binds those hashes, not an assumption that the workspace was otherwise stationary.

## 2. SERIOUS CHALLENGES

Three D3 challenges prevent acceptance:

1. **SC627-01:** session/grant suspension does not define containment of lost processor restrictions or quarantines.
2. **SC627-02:** deletion can become `complete` despite a surviving untracked archive, contradicting an expressly accepted refinement.
3. **SC627-03:** the unproven-restore branch is unreconciled with the retained retrieval annex and acceptance oracles.

These challenge the proposed concretization. They do not establish that optional backup itself is unsound, or that accepted D1/D2 need amendment.

## 3. Findings

### SC627-01 — High, blocking: lost restrictive state is not contained by suspending sessions and grants

**Location:** core §12.7, lines 1274–1281; §13 restore row, line 1319; T176. Interactions: §§7.3.1, 7.3.4, 7.4 and 7.7; D4 0.41 §§14.1 and 17.

**Counterexample.**

1. Archive A contains scope configuration permitting processor P.
2. The owner subsequently removes P from that scope’s eligible-processor list. The narrowing is recorded in the recovery log.
3. The machine and newer log are lost.
4. A is restored. The owner acknowledges the unproven interval. Every old session and non-owner grant is suspended, satisfying the new rule.
5. Processing resumes using A’s old eligible-processor list. The owner’s own operation, or a component-role worker, sends restored content to P.

The lost restriction is a **scope configuration**, not a grant to P as a UPMS principal. Suspending grants therefore does not necessarily revoke it. Service and front-end principals are explicitly governed by component roles rather than scope permissions (§7.3.1). Later slices add the analogous lost-quarantine case: a worker can process content whose quarantine vanished.

The same distinction matters for own-record and oversight entitlements, administrator authority, and anonymous-role access. These cannot simply be assumed equivalent to explicit grants.

Disclosure that restrictive controls may be missing is honest about the loss, but it does not define which restored authority may authorize a new disclosure. The acknowledgment specifically warns that deleted content may return; it does not establish a reviewed replacement for every potentially lost security control.

**Bounded repair.** Define the unproven restore’s activation boundary using the existing authorization and containment machinery. Before ordinary processing or release resumes, uncertain processor eligibility, component authority, quarantine/restriction state and non-grant entitlements must either be reconciled or remain conservatively contained. Define what an owner review authorizes and how new sessions are treated.

If the intended policy instead permits blanket reactivation of pre-archive restrictions after acknowledgment, state that widening explicitly and obtain the owner’s decision on its consequences. Do not describe grant suspension as covering it already. Extend T176 with a lost processor removal in Slice 1a-core and lost quarantine/component-role and entitlement cases in later slices.

### SC627-02 — High, blocking: `complete` excludes copies the accepted refinement says must prevent completion

**Location:** core §12.7, lines 1285–1291; B1; T177. Governing input: D-163 record §1 refinement 2, accepted by §2.

**Counterexample.**

1. UPMS writes archive A containing record X.
2. The owner manually copies A to removable storage outside UPMS’s configured targets—the portable-archive workflow the owner requested.
3. X is deleted. All tracked archives are replaced or rotated out.
4. No copy remains on UPMS’s list, so §12.7 and T177 permit `complete`.
5. The manually copied A still contains X and its wrapped key material.

The status’s disclaimer that outside copies are untracked does not satisfy the accepted refinement: the system “never reports a deletion complete while one may exist.” Keeping tombstones for the live instance does not remove the external archive; it also cannot supply a tombstone lost with the machine.

**Bounded repair.** Keep the existing distinction between live purge and backup completion, but make unresolved external-copy uncertainty prevent unqualified `complete`. A standing “untracked portable copies may remain” limitation can serve without inventing a registry of unknowable copies. Alternatively, obtain an explicit owner decision narrowing `complete` to managed surfaces and change its wording and tests accordingly.

For provider-held and unreachable copies, also distinguish verified removal, owner attestation and provider-policy expiry. A stated retention period is not evidence of removal where its applicability or upper bound is unknown.

### SC627-03 — High, blocking: retained D3 requirements disagree about when an unproven restore may serve

**Location:** core §§12.4 and 12.7, §15.1 T04/T13/T176; retrieval-and-scale annex 6.26 R12 item 1, line 173; A.37’s “every other rule … is kept” and T13 tension assessment.

**Counterexample.**

Take T176’s own trajectory: archive, then delete X and revoke a grant, lose the machine and newer log, restore the archive, and obtain the owner’s acknowledgment.

The proposed branch permits reopening with disclosed uncertainty and suspended grants. But:

- R12 still requires the **latest recovery-log position proven** before minimum service.
- T13 retains unconditional assertions that deleted content is never resurrected and restrictive controls survive the recovery window.
- T04 still says removed spans and old derived representations never return after restoring an old backup.

An implementation that opens under the new branch cannot meet the retained proof requirement. An implementation that always obeys R12 cannot provide the intended acknowledged archive-only recovery. The test suite also lacks a consistent discriminator between the proven and unproven cases.

**Bounded repair.** Revise the retained annex through its frozen-document revision process, or supply an explicit accepted compatibility amendment. Scope T04/T13’s preservation guarantees to restores with the necessary surviving recovery evidence, and separately specify the acknowledged-loss behavior and containment required by SC627-01. Preserve sealed/canonical consistency in both cases.

A.37 must describe these as conditionalized guarantees. Its present claim that T13/U1–U3 are simply preserved is incomplete.

### F627-04 — Medium, repair before acceptance: the warning rule omits “no successful off-machine archive”

**Location:** core §12.7, lines 1241, 1248 and 1258–1266; §13 archive-failure row; T178.

**Counterexample.**

The owner enables a cloud target. Its first upload fails verification. There is no online replica and no verified off-machine archive.

An off-machine method is enabled, so the first warning condition is false. There is no newest verified archive whose age can be compared with twice its period, so the second condition is undefined. The rule does not require the warning accepted in refinement 6.

A declared sync folder makes the distinction especially important: an owner declaration is explicitly not adapter verification.

Also, “the periodic schedule bounds the loss” is too strong when periodic runs can fail indefinitely or only produce local copies.

**Bounded repair.** Require a warning when no qualifying off-machine success exists, and distinguish verified copies from owner-declared copies. Define the no-success and manual-only cases. Describe the schedule as an attempt cadence; machine-loss recovery is bounded by the last qualifying successful cut, subject to its stated availability assumptions.

The twice-period threshold is an author-proposed operational choice, not a numeric value the owner explicitly accepted.

## 4. Other requested checks

### Owner fidelity

The optional methods, combined use, manual/periodic/shutdown triggers, cloud targets and per-target single/dated policies follow D-163/D-164.

- **N = 3:** explicitly marked proposed. D-164 leaves N to D4/profile choice. T175’s N = 3 is a legitimate test configuration and must not be read as ratification of that default.
- **Warnings:** the owner accepted a warning when no archive was recently copied off-machine. The twice-period threshold and session-orientation placement are author refinements.
- **Acknowledgment and grant suspension:** proposed architectural safeguards, not quoted owner decisions. Their proposal is within drafting scope; their adequacy remains subject to SC627-01.
- **Refinement 2:** not faithfully implemented because of SC627-02.
- **Refinements 1, 3, 4 and 5:** represented in direction. Encryption realization and mode transitions still need D4 evidence.

### Protection and failure cases

The replacement order is sound as a D3 requirement: write separately, verify, then replace or rotate. Failed verification must leave the previous copy intact and must not advance the successful-recovery position.

The sync-client distinction is useful: a declared copy must remain visibly declared. For unreachable targets, the last verified archive is historical evidence, not a fresh availability check; status should show both the failure and that last success.

Disabling the online replica explicitly weakens protection and permits local progress; re-enabling must resynchronize before restoring the stronger statement.

I did **not** retain an outage finding based on “other commits continue.” D4 0.41 §14.3 distinguishes the log-copy service from the data replica: a data-replica outage blocks captures and release records. That existing interpretation defeats the simple counterexample in which an enabled synchronous replica silently permits canonical-only acknowledgments.

Shutdown backup is correctly best-effort. A crash before it leaves the previous successful archive as the recovery point, not the scheduled shutdown time.

### Restore, consistency and proof

The archive’s required consistent cut includes canonical state, payloads, log, configuration, schemas and key material, with sealed state at the same point. That is an adequate **architectural obligation**; it is not yet an executed snapshot protocol. D4 must bind these positions, keys and payload closure and define treatment of in-flight log operations.

The proven branch retains the intended restrictive replay, missing-reference disclosure and sealed-state consistency requirements. Actual proof must establish latestness, not merely integrity or a position newer than the archive.

One new transition requires particular care:

> Archive and replica exist; the owner disables replication during an outage; later local restrictions commit; the primary is lost; the surviving replica still has an authenticated old head.

That head alone no longer proves latestness. The next D4 revision must qualify its existing “off-site head” proof by replication-mode continuity, or classify this restore as unproven. It must not reuse the old mandatory-replication proof criterion unchanged.

### Deletion and security

Lifetime tombstones are a reasonable conservative response to indefinitely retained portable copies. The unchanged §12.4 payload-free survivor rule still applies: opaque identities and necessary metadata may survive, not deleted text, sensitive names, free-form reasons or low-entropy plaintext hashes. Lifetime retention does not itself guarantee that tombstones survive loss of every newer copy.

The recovery-key warning correctly states both consequences: loss prevents restoration; possession with an archive permits reading it. Key rotation protects later archives only.

D4 must specify an unattended encryption mechanism compatible with the owner retaining the recovery secret—for example, a public encryption key with an offline private recovery key. Merely retaining a verifier for a symmetric secret would not provide that capability. No cryptographic implementation was inspected.

Target credentials are expressly excluded from records, archives, exports and logs. Provider-visible names, sizes and times remain metadata residuals; ciphertext is not a claim of metadata invisibility.

For sealed data, the archive and recovery key confer storage-and-key control. That residual is stated at enablement. It must remain distinct from permission to expose sealed identities through ordinary administrator APIs: restored in-product access still obeys the anonymous annex. D4 should bind recovery-key custodians to the disclosed trusted-operator boundary; this review does not qualify that deployment arrangement.

The new operation family has administrator-mode guards, and unproven acknowledgment is reserved to the tenant owner. D4 must make the narrower owner-only enable/disable rule explicit and define the authority under which configured automatic jobs run.

## 5. Consumers and required D4 changes

| Consumer | Assessment |
| --- | --- |
| **D1 1.22 F-31** | Naming the lost interval preserves the “as held then” incompleteness rule in direction. It does not excuse unsafe present-day disclosure. |
| **D2 1.11** | No numerical-method change is required. It is nevertheless relevant: restored/rebuilt summaries must preserve §3.4’s coverage/version conditions, and eligibility must precede approximate retrieval under §5.2. A.37’s blanket “inapplicable” assessment is too broad. |
| **Retrieval annex** | R11’s key inventory and unclaimed cryptographic erasure remain applicable. R12’s unconditional proof precondition needs reconciliation under SC627-03. |
| **Anonymous annex** | Sealed/canonical consistency and role-bound restored access remain mandatory. Recovery custody needs the explicit operator boundary described above. |
| **D4 0.41 / evidence 1.43** | Their mandatory-secondary path remains a conservative supported deployment. They do not implement the new optional modes. Some assumptions—notably latest-head proof—must change before optional disabling is introduced. |

The next D4/evidence revision must cover:

1. Mode configuration, recorded transitions, synchronization, local durability and mode-aware latestness proof.
2. Archive format, authenticated manifest, consistent-cut acquisition, key wrapping, sealed-state closure, crash-safe publication and isolated test restore.
3. Target adapters, credentials outside archives, verification, copy inventories, provider residuals and retention.
4. Unproven-restore containment and review, including processor configuration, component roles, implicit entitlements, session renewal and later quarantine/sealing cases.
5. Lifetime tombstones, external-copy uncertainty and truthful deletion completion.
6. CLI/status/orientation surfaces and authority for automatic triggers.
7. Separate online, archive-only, local-only and disabled-mode evidence; T174–T179; revised T04/T13/T156, RL-1 and key-recovery cases.
8. Gate 0 archive-round-trip evidence, with online-only probes qualified separately.

The accepted D4 startup/restore distinction from D-150 must remain intact. Optional backup does not authorize treating an unresolved restore operation as an ordinary-startup `void`.

## 6. Scope and exact replay

**A.37 replay is exact.** I applied its 22 `Was`/`Now` replacements in order, in memory. Each old passage occurred exactly once. The result was byte-for-byte identical to 6.27 and hashed to:

`6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e`

The changed passages concern backup/recovery/deletion contracts, their API and deployment consequences, tests, gate evidence and metadata. No unrelated semantic edit was found.

The stale D1 1.20 references remain unchanged, as the request states. Ratification records bind D1 1.22 and D2 1.11; the stale prose does not demote them.

Exact replay establishes provenance of the change. It does not resolve the contradictions identified above.

## 7. Recorded-tension search

I searched local `workplans/active`, `workplans/archive` and `history` by current and predecessor authority names and by restore, recovery, deletion, “as held then,” R-14, F62-07, R64-04 and U1–U3. I followed relevant matches into original review passages, owner decisions, the 6.25 closure ledger, current ratifications and A.37. Rename-following Git history was inspected for D1 1.22 and D2 1.11.

The native GitHub issue query failed with **`error connecting to api.github.com`**. Native issues, original owner conversations, unmatched terminology and exhaustive historical dispositions remain coverage limits. No unavailable source is treated as empty.

| Record / binding | Recorded entries inspected | Assessment for this revision |
| --- | --- | --- |
| **R-14**, restrictive-control recovery | Claude Opus 5.5’s 6.1 review raises it; Claude Fable 5.1’s 6.2 review says **Repaired; residual**, pointing to F62-07; Codex 6.4 says **Partial/open**; Astra’s 6.25 ledger says **closed** under synchronous recovery of every restrictive control. | Its protection remains relevant. Optional loss changes the old closure premise; SC627-01 requires a new disposition for unproven restores. |
| **F62-07**, silent loss and latest-position proof | Fable 5.1 raises it against core 6.2/D1 F-31; D-65 records the owner’s synchronous-log and disclosure decision; Codex 6.4 says **Partial/open** with R64-04 limits; Astra’s ledger says **closed**. | D-163 intentionally relaxes durability outside online mode. Disclosure is retained, but proof and activation consequences need the distinctions in §§3–5 above. |
| **R64-04**, payload erasure, dependencies and outage | Codex’s 6.4 review records a required qualification/concretization finding, expressly not an architectural impossibility; D-84 records the owner’s direction; Astra’s ledger says **closed** by §12.4. | Existing all-surface obligations remain. Archives add copy surfaces; this review does not reopen the historical finding merely because runtime evidence was not inspected. |
| **U1–U3** | Codex 6.4 records partial repair and unexecuted atomicity/outage proof; Astra’s ledger records **closed** against core 6.25. A.37, by Claude Opus 5.5, says **applicable**, preserved with an acknowledged case. | Proven recovery retains the documentary contract. The unproven branch cannot inherit the same unconditional closure; SC627-03 applies. |
| **A.37: D1 F-31** | Claude marks **applicable and preserved**, proposed until acceptance. | Supported for interval disclosure, within the stated reading boundary. |
| **A.37: D2 1.11** | Claude marks **inapplicable** because no backup/restore clause was found. | Too broad: restored index/version and eligibility obligations still depend on D2. No new D2 defect established. |
| **F625-01 / F-D122-01** | D-135 carries the D2 unit-cell issue as editorial debt; D1 ratification carries the historical predecessor-label issue. | Neither defeats optional backup. Neither is silently closed here. |

The historical documents identify their AI asserters in their content. Git account attribution does not authenticate the human or agent behind each statement or establish dispositioning authority. These are revision-scoped assessments, not edits to historical statuses.

The earlier D1 1.22 review’s authorship/reputation tension search was also consulted. Its bounded dispositions do not supply independent closure of recovery questions.

## 8. Decision and disclosures

**NO-PASS for core 6.27 as the successor of core 6.26.**

The decision rests on concrete counterexamples: a lost processor restriction can escape the stated suspension rule; a surviving manually copied archive can coexist with `complete`; and an acknowledged unproven restore cannot satisfy the retained proof requirement and unconditional restoration oracles.

The optional-backup direction, explicit protection reporting and replace-after-verification policy are worth retaining. Repair the bounded contracts above without editing the frozen candidate in place.

- **Material findings:** SC627-01–SC627-03 and F627-04. No new scientific result or D2 numerical defect was established.
- **Realized results:** I produced hash comparisons and an exact textual replay result. I did not produce, run or review realized UPMS backup, restoration, deletion, cloud-provider or scientific benchmark results. This record is documentary review evidence only.
- **Variants:** Two text versions, 6.26 and 6.27, were compared. Multiple hypothetical failure configurations were reasoned through; no implementation, model, parameter or empirical analysis variants were run or selected. Earlier authors’ complete search histories were not reconstructed.
- **Inspectability:** A.37 names material backup records, readers and routine questions and marks the protection statement within the deliverable. This review accepts no additional product surface or owner policy.
- **Authority:** Core 6.26 remains accepted-current. Gate 0 remains unpassed.

