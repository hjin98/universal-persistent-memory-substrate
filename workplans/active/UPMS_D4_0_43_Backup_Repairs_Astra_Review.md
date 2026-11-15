# UPMS D4 0.43 Backup Repairs Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family; requested model GPT-6 Astra (`gpt-6-astra`). The serving backend was not independently attested.  
**Harness:** Codex; read-only filesystem inspection and in-memory document checks. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design and software-implementation skills applied.

This review is outside the Claude author family. It uses earlier OpenAI-family reviews and is therefore not blind corroboration. No files were written, created, renamed or deleted.

## 1. Files, hashes and scope

Paths below are relative to `workplans/active/`.

All seven supplied hashes matched, including the final recheck.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_42_Optional_Backup_Astra_Review.md` | `f31604bc14acd8431a3122971d46ac3b0ca2293660f23effba5bbcd70735d0aa` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` | `475c30b12ea86eac99d45eed08a97aeb1f69095400ac672bd66d5d00f62804bf` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43_Change_History.md` | `b37bd5a33a5a2fdfc8e3ca87c8732774bc3b47541b52bdf4016f3d6a1e49935c` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md` | `1b0857d50cc1b6cb42fa6e364dd03bbdd647b57ea2f563643b96a90028f94a5b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45_Change_History.md` | `5bdec3bd8d485863e54d5c18e0ef8d3ad0c2be1fd9755d1245d864e5c313f2ec` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` | `59e0128af58cc21e209955d11c221e6f13952f6db81d9b98bf11633d87b7b947` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_49_Change_History.md` | `190ece7ab6bd8634570829259429d7d050b14a79c5a3accb9aa16134f3d301eb` |

The previous package’s 14 input hashes also matched. Its input table is incorporated by reference, without implying that every unchanged passage was freshly reviewed.

The principal parent bindings were verified:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |

I inspected all replacements in the three change maps; the interacting D4 commit, idempotency, authorization, deletion, recovery and key contracts; BK-1 through BK-10, fixtures and affected inventory rows; the profile’s changed bindings; core §12.7 and relevant recovery/trust clauses; annex R11–R12; and selected authority and tension records.

This is a documentary repair review. I did not freshly review every unchanged clause, inspect the backup implementation, or examine real archives, provider accounts, KMS deployments or underlying probe results.

## 2. SERIOUS CHALLENGE

### SC-D443-01 — High, blocking: waiting does not put later decisions inside the fixed copied prefix

**Owner:** D4 archive acquisition.

**Location:** D4 §14.5 step 4, line 687; §14.2 steps 2–4, lines 610–614; R-20. Evidence BK-10(a), line 376, and C-14.5-6/C-14.5-20.

The writer reads a head, waits for operations through that head to be decided, and then copies only through **that same head**. Decisions are separate appended entries. Waiting cannot insert them into an earlier prefix.

**Concrete counterexample:**

1. The database snapshot precedes operation O.
2. O is appended at log position 100. Its canonical attempt subsequently reaches `void`, but its decision append is delayed.
3. After copying payloads and keys, the archive writer reads head `H = 100`.
4. While it waits, `void(O)` becomes durable at position 101.
5. Every operation through H is now decided. The writer copies positions 1–100, exactly as specified.
6. The archive contains O without its decision or canonical outcome row. Machine loss removes position 101.
7. Restore correctly contains O under the repaired §14.4. It cannot produce BK-10(a)’s required outcome that the archive holds the void decision.

The automatic erroneous commit from SC-D442-01 is prevented, but the asserted acquisition repair is false. The inconsistency exists even with one operation, no concurrent new operations, and a healthy local log.

**Bounded repair:** Define the copied boundary by decision closure, not merely by waiting for decisions outside it. Every included operation requiring a logged decision must have that decision in the archive, or the archive must explicitly retain the unresolved condition without claiming otherwise. If the cutoff advances, account for operations newly included by that advance and bound the process; simply rereading the head once does not establish closure. Extend BK-10 to assert the actual operation and decision positions included.

This challenges the proposed D4 acquisition rule. It establishes no new defect in D1, D2 or the conditional D3 parent.

## 3. Findings

### F-D443-01 — High, blocking: a known retention bound does not make a hidden copy disappear immediately

**Location:** D4 §14.5 reconciliation, line 743; §12.6 completion, lines 533–537. Evidence BK-5(b), line 371, and C-14.5-24.

Provider-held residuals are added only when the named remote target lacks a provider-stated retention bound.

**Concrete counterexample:**

1. Archive A knows target T.
2. After A, T receives archive B containing X. B is removed from the ordinary listing but retained as a hidden provider copy.
3. T has an applicable maximum retention of one day after removal.
4. The primary and newer inventory are lost. A is restored one hour after B’s removal.
5. The owner names T accurately. Its ordinary rescan succeeds but does not expose B.
6. Because T has a stated bound, reconciliation adds no residual for B.
7. After cleaning the listed copies, deletion can reach `managed_complete` while B remains recoverable for up to another 23 hours.

An accurate attestation that no copies exist **outside** UPMS’s targets would not cure this omission: B is on T.

**Bounded repair:** Account for potentially hidden copies whether retention is known or unknown. A known bound supplies an exit condition only after a defensible expiry time has passed. Where the original retention-start event was lost, use a conservative established bound or retain uncertainty. Test reconciliation both before and after that expiry.

The `unknown`-retention branch of F-D442-03 is substantially repaired; the bounded-retention branch remains defective.

### F-D443-02 — High, blocking: `--apply` does not separate a new operation from the old request’s historical outcome

**Location:** D4 §14.4 step 3, lines 661 and 664; §14.1 request binding, line 604; §14.2 steps 3–4, lines 611–612; §§6.2 and 12.6. Evidence BK-10(c).

The text calls `--apply` a new commit, but specifies a decision for the old operation and invokes only steps 3–4. Those steps use the existing entry, request binding and allocated identities. Replay then recreates the old request’s idempotency result from that decision.

**Concrete counterexample:**

1. Original request R reaches a canonical `preview_changed` result. Its void row and receipt are lost; only its operation entry survives with an older archive.
2. Restore correctly treats R’s historical outcome as unknown.
3. In the restored current state, the owner deliberately chooses `--apply`; the current target set permits the operation.
4. Following steps 3–4, the implementation commits using R’s saved binding and appends a commit decision for R with `basis: owner_resolution`.
5. Section 14.4 recreates R’s idempotency outcome as success. Retrying R now returns success, although the original request terminated with `preview_changed`.

Explicit authorization for a new operation does not establish the old request’s historical success. The extra decision basis is useful, but the specified retry and replay rules do not preserve that distinction.

A related boundary needs an explicit rule: a saved bulk `deletion_schedule` contains `execute_at`. Applying it as a new operation must derive a new cancellable delay from the new confirmation, rather than reuse a time already in the past.

**Bounded repair:** Give owner resolution its own attributable request and durable outcome. Preserve the old operation as historically unresolved but dispositioned by the owner; link any newly requested mutation to it. Run the complete current operation construction and validation path, including fresh operation-dependent fields and any required preview, before its normal log-first commit. Specify retries, crashes before and after the new commit, repeated resolutions, and clearing containment only when all relevant unresolved entries are dispositioned.

The existing §6.1 transaction already requires authentication, authorization, expected revisions, dependencies and barriers. The defect is not that these checks are wholly absent; it is that the new-operation identity and reconstruction contract are incomplete.

D-150’s automatic startup/restore distinction remains intact at initial recovery. Owner disposition must also be distinguished from inferring an historical `void`, consistent with core §12.7’s unresolved-operation rule.

### F-D443-03 — Medium, repair before acceptance: reconciliation’s new durable state lacks a complete log representation

**Location:** D4 §5.2 `unresolved_copy`, line 175; §14.1 `archive_copy` and `attestation`, lines 598–600; §14.5, lines 743–746.

The new row includes named targets, scan outcomes/times and residual entries, and expressly says these are replayed from `attestation` and `archive_copy`. Their enumerated replayable fields do not carry the complete information.

**Concrete counterexample:** After archive A, the owner reconciles a previous restore against target T. T’s listing is empty; a successful scan is recorded and an unknown-retention residual is added. The canonical state is subsequently lost while the recovery log survives. An `attestation` containing only its subject, restore identity and time cannot reconstruct the named target, successful scan and residual. There need be no discovered archive to supply an `archive_copy` entry.

The replay implementation must either invent information, omit the residual, or conservatively reopen an obligation that the specification says is replayable. Those outcomes are materially different.

**Bounded repair:** Extend the existing replayable state to encode the content-free reconciliation information required for reconstruction, including the distinction between reconciliation and `--none`. Bind residual identity and exit basis. Test restoration from a snapshot preceding both a successful reconciliation and an interrupted scan.

This is an incompleteness in the proposed durable contract, not a request for another registry.

### F-D443-04 — Medium, repair before acceptance: several repaired evidence claims still lack discriminating stimuli

**Location:** Evidence BK-1, BK-3, BK-5 and BK-10, lines 367–376; C-14.4-29, line 1139; C-14.5-19 and C-14.5-24.

Concrete wrong implementations can still pass the specified trajectories:

| Claimed property | Wrong implementation that escapes the stated stimulus |
| --- | --- |
| Local-log provenance and greatest-head requirement | Accept any authenticated file at the local-log path. BK-3(i) supplies a genuinely surviving log; BK-10(c) also supplies a surviving log. Neither supplies a copied-volume prefix or a local head behind another discovered head. |
| Both replica witnesses are necessary | Accept continuity attestation even when a newer disable marker exists. BK-3(ii) does not explicitly pair a conflicting marker with an affirmative attestation; its unreachable-target branch also removes the attestation. |
| Missing objects fail with `archive_failed{incomplete}` | Correctly pin objects but publish an incomplete archive when an object is already missing. BK-1 tests concurrent purge/rotation; it does not explicitly remove a required object despite the pin. |
| Reconciliation preserves hidden copies until known expiry | Add residuals only for `unknown` retention. BK-5 does not explicitly assert the lost-inventory, hidden-version branch before a known retention period expires. |
| Owner resolution is a fresh operation | Reuse the old request binding, receipt and schedule. BK-10(c) checks immediate resolution and failed preconditions, not original-request retries, delayed bulk execution or another restore after resolution. |

BK-10(a) has the right intended oracle, but the candidate writer cannot satisfy it under SC-D443-01.

**Bounded repair:** Add these paired fault states and assertions at the real owners. Update inventory claims to match the actual stimuli. The future clause-mutation campaign cannot substitute for a missing discriminating state.

### F-D443-05 — Medium, repair before acceptance: “fully” validated discovery omits part-integrity validation

**Location:** D4 §14.5 discovery, lines 712–717; compare §14.4 archive validation, lines 647–648. Evidence BK-1(d) and BK-2.

Discovery’s enumerated checks cover signature and identity agreement, but omit the part digests required by restore.

**Concrete counterexample:** A target holds older valid archive O and newer archive N whose signature and identities are valid but whose manifest contains a wrong part digest—the signed-invalid fixture already required by BK-1(d). Discovery’s listed checks accept N and offer it as the newest valid candidate. Restore rejects it. Repeating discovery can offer N again while O is usable.

**Bounded repair:** Make discovery use the complete archive-validation predicate, including part digests and required-part completeness, before calling a candidate valid. Add a target containing both O and the signed-invalid N. Qualify the “at least one complete, recorded archive” crash guarantee by the existence of a prior successful archive; it cannot hold before the first publication.

The unique-name publication sequence itself removes the original delete-inside-replacement counterexample.

## 4. Specific review questions

### Writer wait, outages and archive pins

The stated time bounds prevent an individual wait from lasting indefinitely: ten minutes for undecided log entries and at most two hours for the build pin, with a separate 120-second shutdown bound.

A sustained log-copy outage in replica mode can nevertheless prevent every attempted archive from succeeding until the replica recovers or the owner disables it. That is compatible with the parent’s best-effort schedule; it must remain a failed/stale protection state, not a successful backup.

I found no necessary permanent deadlock between the pin and purge in the written ordering. The pin delays physical removal; the logged deletion decision need not wait for physical purge. Failure must release the pin even if durable recording or replication of the failure is itself pending. This is documentary reasoning, not a demonstrated liveness result.

SC-D443-01 remains independent of these bounds: a short successful wait still copies the wrong prefix.

### Continuity attestation

An accurate owner attestation is admissible as an **operator-supplied premise** under the trusted-operator interpretation of core §12.7. It is not a second independent technical proof of continuity. Marker absence supplies no positive evidence when relevant targets are unreachable.

The repaired text removes the original inference from the replica’s own lack of a disable entry. It also explicitly excludes a copied-volume log as a local witness and discloses the volume-rollback trust assumption.

The weakness of the continuity attestation is less clearly disclosed at its point of use. The specified prompt shows the head’s time, but does not expressly explain that a mistaken recollection can classify an incomplete log as proven and bypass unproven-restore containment. The prompt should identify this dependency, preserve an “unknown” route to the unproven branch, and durably bind the attestation to the restore, candidate head and observed markers. I treat this as a qualification on closure of F-D442-01, not evidence that owner attestations are categorically forbidden.

### Containment and administration

The `und` capture/query rule removes the language-identifier contradiction. Visibility before `scope_contained` removes the specific existence oracle for unreadable targets. F-MULTI makes the extra principal and scope an explicit test fixture.

R-25 provides a bounded realization of administrator-mode safeguards in this slice: owner direct entry, re-authentication, reason and one-command validity, with agent sessions excluded. It does not introduce a general administrator mode.

### Cryptography and rollback

The revised signature claim correctly disclaims freshness and signing-key-compromise resistance. Identity agreement and showing the cut improve restore selection. The log-key forging capability is disclosed within the trusted-operator boundary.

An older genuine archive still verifies. Its signature must never establish latestness; the proof or unproven branch remains necessary. No cryptographic or provider implementation was qualified here.

## 5. Disposition of the previous findings

“Closed” below means the bounded documentary counterexample is removed, not that runtime behavior has been demonstrated.

| Previous finding | Disposition |
| --- | --- |
| **SC-D442-01** | **Partially repaired; remains open.** Restore no longer automatically commits or voids an entry without an outcome row. Decision transport fails under SC-D443-01; owner resolution remains incomplete under F-D443-02. |
| **F-D442-01** | **Original stale-replica and copied-volume inferences repaired conditionally on accurate operator testimony.** Continuity disclosure/persistence needs clarification; negative evidence remains incomplete under F-D443-04. |
| **F-D442-02** | **Closed for the specified counterexamples.** Disabled-secondary copies remain listed, their exits are explicit, and purge duties are mode-aware. |
| **F-D442-03** | **Partially repaired; open.** Failed scans remain open and unknown-retention residuals are added. Known-but-unexpired hidden copies escape under F-D443-01; replay representation is incomplete under F-D443-03. |
| **F-D442-04** | **Publication overwrite counterexample closed; discovery repair incomplete.** Own names and durable `current` before old-copy deletion preserve the earlier archive. F-D443-05 remains. |
| **F-D442-05** | **Signing-key and concurrent-removal mechanisms repaired.** Explicit signing-key export, bounded pins and fail-closed missing-object handling address the original cases. The missing-object negative stimulus remains open under F-D443-04. |
| **F-D442-06** | **Closed for the language-identifier and indistinguishability counterexamples.** Processor-free `und` behavior and visibility-first refusal are specified and stimulated. |
| **F-D442-07** | **Closed for this slice.** R-25 supplies concrete re-authenticated direct-entry behavior and a negative control. |
| **F-D442-08** | **Partially repaired; open.** The impossible blocker oracle is removed and most requested trajectories are added. Remaining discrimination gaps are F-D443-04; BK-10 conflicts with the writer rule. |
| **F-D442-09** | **Closed for the identified profile inconsistencies.** Egress, recovery rows, P-8, proposed P-13 timing and P-14 visibility are reconciled. This does not qualify the provider or deployment. |
| **F-D442-10** | **Closed for the original claim/disclosure defect.** Freshness and key-compromise limits are stated; identity agreement and cut confirmation are required. |

The evidence repairs are substantive:

| Case | Assessment |
| --- | --- |
| **BK-1** | Adds concurrent cut/purge/key rotation, live-instance replacement, second backup and signed-invalid inputs. Missing-object failure needs its own stimulus. |
| **BK-2** | Exercises publication boundaries, a no-move target and concurrent capture during stalled upload. Needs the mixed valid/invalid discovery case. |
| **BK-3** | Replaces the impossible blocker with a logged restriction tag; includes stale-replica and processor-removal branches. Provenance and independent-witness negatives remain incomplete. |
| **BK-4** | Adds the owner-agent indistinguishability comparison and explicit fixture extension; preserves D-150 separation. |
| **BK-5** | Adds hidden versions, interrupted scans and disabled-secondary exits. Known-retention lost inventory remains insufficiently specified. |
| **BK-6** | Adds disable/resynchronization crashes and configured-versus-effective protection. |
| **BK-7** | Adds commit progress during stalled shutdown archiving. |
| **BK-8** | Adds the recovery-private-key storage scan and signing continuity after restore. |
| **BK-9** | Adds ordinary process-failure durability in `none` mode. |
| **BK-10** | Targets the right lost-void and pending cases, but cannot establish closure of the present acquisition and resolution rules. |

F-MODE now explicitly assigns the previously omitted replica branches, including C-2 and T13(d)/(g). No product-mode expansion follows from F-MULTI.

## 6. Change-map replay and inventory

Every `Was` passage occurred exactly once when its replacement was applied in order, entirely in memory.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.42 → 0.43 | 30 | Byte-identical |
| Evidence 1.44 → 1.45 | 20 | Byte-identical |
| Profile 0.48 → 0.49 | 9 | Byte-identical |

No unrecorded byte changes were found. The changes concern the requested backup repairs and their integration surfaces. The new owner-resolution command is within the repair’s subject matter, but its semantic obligations are not closed by exact textual replay.

Appendix B has **728 unique identifiers**, with 14 additions and no removals:

| Status | Count |
| --- | ---: |
| covered | 670 |
| structural | 30 |
| not-testable | 22 |
| later-slice | 3 |
| owner-blocked | 3 |
| **Total** | **728** |

These are designed-coverage counts, not executed passes. Some retained descriptions also need reconciliation: C-14.5-11 still describes retaining the temporary copy for non-atomic replacement, and C-14.5-13 omits the new archive-identity prefix from its name description. Evidence §8.1 item 8 still says probe-produced retention statements become profile bindings, whereas repaired P-14 expressly limits observations to visibility.

## 7. Fresh search for recorded tensions

Beyond relying on the preceding backup review, I freshly searched local `workplans/active`, `workplans/archive` and `history` for the current D1/D2 identities, predecessor revisions, F-53, F62-07, R64-04, SC-I2-01 and related findings. I inspected rename-following Git history for D1 1.22 and D2 1.11, their ratification records, relevant formulation clauses, the recovery closure ledger, semantic history and additional implementation-review records.

| Record or tension | Entries and attributed asserters inspected | Consequence |
| --- | --- | --- |
| **D1 F-31 and F-53** | Accepted D1 1.22: historical outcomes remain distinct from later changes; commands require the exact confirmed target set. | Supports F-D443-02’s separation of historical resolution from a newly authorized mutation. No defect in these D1 rules was established. |
| **SC-I2-01 / D-150** | Astra’s startup challenge; Claude’s record attributing the direction to Sam; subsequent history and review dispositions. | Ordinary startup remains distinct from restore. Owner resolution must not silently erase that distinction. |
| **F62-07 / R64-04** | Astra’s 6.25 closure ledger records closure under synchronous recovery, replay closure and explicit missing-reference rules; optional-backup reviews change applicability. | Those historical closures do not establish the new archive acquisition or reconciliation contracts. |
| **F-G0-33 / F-G0-37** | Codex’s 0.8 review raises missing summary-failure stimulus; 0.9 records that repair and raises post-detection containment; 1.0 records its specification repair. | D2 1.11 §3.4 remains an obligation for restored/rebuilt summaries. No new D2 contradiction was established. |
| **F-I9-01 / F-I10-01** | Astra’s eighth repair review reports concurrent payload-publication loss; the ninth records its repair and reports a separate nonblocking startup reauthorization interruption. | Additional local recovery/concurrency tensions were inspected. These are implementation findings, not evidence that the proposed archive protocol has run or that D1/D2 are defective. |
| **F-D122-01 / F625-01** | Ratification records carry the historical-label and unit-cell editorial debts. | Neither is closed by this review. |

The additional implementation records were hash-bound as follows:

| Record | SHA-256 |
| --- | --- |
| `UPMS_Slice_1a_Core_Eighth_Review_Repairs_Astra_Review.md` | `f5c17f5892b48bbe420d92f96f60992ea22f7fcf73c24d73d5a4139dab01e481` |
| `UPMS_Slice_1a_Core_Ninth_Review_Repairs_Astra_Review.md` | `02368f6d0eaf57ca6e6012d5e3151564f4c05cc0a10f86b29dc0f53479ffee2e` |

These are content-attributed asserters, not identities authenticated from filesystem accounts. Recorded closure entries were inspected as scoped claims, not silently promoted to present applicability.

The native GitHub issue query failed with `error connecting to api.github.com`; no connected GitHub issue tool was available. Native issues, original owner conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The PEM discovery root is absent.

Within that search, I found no new unraised contradiction in accepted D1 1.22 or D2 1.11. The material defects identified here belong to D4 concretization and its evidence.

## 8. Decision and disclosures

**NO-PASS for D4 0.43 with evidence 1.45 and profile 0.49, conditional on core 6.29 and annex 6.28.**

The verdict rests on concrete counterexamples, principally:

- a decision appended during the writer’s wait lies beyond the copied head;
- reconciliation omits a hidden provider copy before its known retention expires;
- owner `--apply` can replace the old request’s historical outcome with a newly authorized success.

Parent ratification would not remove these defects. Revisions should be delivered as new files with change maps; frozen inputs should remain unchanged.

**Material findings:** SC-D443-01 and F-D443-01 through F-D443-05, plus the stated continuity-disclosure and retained-inventory qualifications. Materiality was assessed against truthful recovery/deletion claims, historical request integrity, destructive-operation safeguards and discriminating evidence.

**Realized results:** I produced hash comparisons, exact change-map replay results and inventory counts. I reviewed documentary reports of earlier implementation findings, but not their underlying runtime results. I produced, ran or reviewed no realized UPMS backup/restore, purge, cryptographic, provider-retention or performance experiment. This record is documentary review evidence for an authority decision, not implementation qualification.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and evaluated the alternative failure trajectories described above. I executed no product variants, parameter searches or held-out evaluations. Earlier authors’ complete selection histories were not reconstructed.

**Persistence and authority:** This response is the review record designated for terminal capture. No repository files were changed. This review does not ratify candidates, pass Gate 0 or qualify a deployment. Memory supplied review-process guidance only; substantive findings use currently inspected records.

