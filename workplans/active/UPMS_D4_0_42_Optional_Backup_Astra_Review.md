# UPMS D4 0.42 Optional Backup Review (Astra)

**Reviewer / asserter:** Codex, OpenAI family. Requested model identity: GPT-6 Astra (`gpt-6-astra`); the serving backend was not independently attested.  
**Harness:** Codex; read-only filesystem inspection, in-memory document checks and primary-source web research. No subagents.  
**Date:** 15 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1; software-implementation and software-design skills applied.

This review is outside the Claude author family. I consulted earlier OpenAI-family reviews, so this is not blind corroboration. I made no filesystem changes.

## 1. Inputs, hashes and reading boundary

Paths in this section are relative to `workplans/active/`.

All **14 supplied hashes matched**, including a final recheck.

| File | SHA-256 | Result |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` | `ed6c5fad9405f24ef5be70a0242f49f7b823e4ea6eeb64ed5b3db6931fdbd4cd` | MATCH |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42_Change_History.md` | `8c74b3d38cdc1d1388550f70d85e465a17cd002847afe6dce386f9db3dac8d5b` | MATCH |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md` | `b5d36c600221156645748c83009e1ec7523f2b2b18ce45135c535ff6de46a171` | MATCH |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44_Change_History.md` | `3c14595d3cb10f53086a1e91a368b168bf39ff089e41de9f06bb74c55837a134` | MATCH |
| `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` | `6141a4de2f0e7aa8a31c896d368bc1f29af940e544117b3e3321c69299146312` | MATCH |
| `UPMS_Pilot_Profile_Binding_Candidate_0_48_Change_History.md` | `ad91807bd1dfd7f8617e232b4fad7d3d2d678bcb02032219176183985f2ddc46` | MATCH |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` | MATCH |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` | MATCH |
| `UPMS_Pilot_Profile_Binding_Candidate_0_47.md` | `1cf3f6cbe58bd1916e5404bdd9514c8cbdb2b9bdb6ec763cb197848805d12000` | MATCH |
| `UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` | `a0ff572a229ddc791dfd0d0677124aa1af5cd6eaee12c6235a93858c1bac9bef` | MATCH |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | MATCH |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | MATCH |
| `UPMS_Core_6_29_Astra_Review.md` | `f536b1a9d51bccdc793b2c54b62e7e76efb8e74c88664cc87aa793a1504d72f4` | MATCH |
| `UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md` | `ebbd352704fc7a8eab8d7e6821ee55521e429c19bc4ae416d7cdc2e917b36d49` | MATCH |

The accepted D1/D2 bindings were checked against their ratification records:

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |

I read the changed passages, the profile, BK-1–BK-9, their fixtures and new clause rows, the relevant inherited recovery cases, D4’s interacting authorization/capture/purge/key contracts, core §§12.4–12.7 and relevant failure, deployment and acceptance clauses, annex R11–R12, and the previous backup reviews. I mechanically processed the complete files for hashing, replay and inventory counts.

I did **not** freshly review every unchanged D4/evidence clause, every core chapter, the complete D1/D2 formulations, or the later-slice annexes. Sealed-store treatment was checked as a closure obligation, not as a fresh review of anonymous-review authorization. No implementation, real archive, cloud account, KMS deployment, provider probe result or original owner conversation was inspected. Statements about earlier probe outcomes remain attributed reports, not independently verified results.

## 2. SERIOUS CHALLENGE

### SC-D442-01 — High, blocking: replay can turn a durably voided request into a committed request

**Owner:** D4 recovery semantics. This challenges a rule retained from accepted D4 0.41; it does not establish a defect in D1 or D2.

**Location:** D4 0.42 §14.4 step 3, line 650; §14.2 step 4, line 601; §14.5 steps 1–4, lines 673–676; reading R-20, line 912. The same successful-precondition inference occurs in D4 0.41 §14.4, line 617.

**Counterexample:**

1. Snapshot `c` contains X. A plan-selected deletion preview identifies exactly X.
2. After `c`, confirmation validates that preview and appends its operation entry.
3. Before the canonical transaction rechecks the preview, an ordinary capture adds matching record Y. Captures do not enter the recovery log.
4. The confirmation fails with `preview_changed`. Its canonical terminal `void` row commits, but execution pauses before the `void` decision reaches the log.
5. The archive copies the log head at that point. Its snapshot contains neither Y nor the terminal void row; its log contains the undecided operation.
6. The machine is lost. Restore replays the entry over `c`, where the plan again selects only X. The preconditions hold.
7. Line 650 therefore decides `commit`, recreates the deletion operation and appends a success decision. For the scheduled bulk deletion, the restored scheduler can subsequently delete X.

The original request had already reached a terminal failure. Passing its preconditions in an older, incomplete state does not prove it was committed, or remained eligible to commit. The archive cannot distinguish this execution from one that stopped before the canonical attempt.

D-150 addressed **failing** preconditions during restore. It does not justify the corresponding inference from **passing** preconditions against an earlier cut. The accepted terminal-result and idempotency contracts are implicated; D1 F-53 explains why losing target-set changes matters.

**Bounded repair:** Do not infer an historical success solely from preconditions holding in an earlier replay state. Require a surviving decision or authoritative outcome row, or contain the unresolved operation unless an operation-specific proof establishes safe resolution. Specify an archive cut/log acquisition rule that preserves the necessary outcomes. Add the above lost-void-row trajectory and its paired genuinely pending control. Keep ordinary startup against intact latest canonical state distinct.

## 3. Other findings

### F-D442-01 — High, blocking: the replica proof checks the wrong interval

**Location:** D4 §14.4 step 2, lines 641–644; §14.5 mode switching, line 670; evidence BK-3(ii)–(iii).

**Counterexample:** Replica R has an authenticated head H showing replication enabled throughout its retained history. R becomes unreachable. The owner disables replication locally, then revokes a processor and deletes X. The primary is lost before resynchronization.

R still satisfies the specified test: its `backup_config` entries show replication enabled “without interruption up to that head.” It contains no evidence of the later disable. Treating H as proven opens restored old permissions without unproven-restore containment.

Core §12.7 requires continuity **up to the loss**, not merely up to the surviving head. Two executions—continued synchronous operation ending at H, and local-only operation after H—can leave exactly the same replica bytes.

The local-log rule also needs a provenance condition. An intact surviving writer log can establish the intended premise; an older valid prefix restored by a volume rollback cannot establish latestness merely by residing at the local-log path. Chain authentication detects modification, not loss of an authenticated suffix.

**Bounded repair:** Define the admissible evidence for writer continuity/latestness. If that evidence is unavailable, use the unproven branch. Do not invent a witness from the absence of a disable entry. BK-3 must erase all newer local state in its disable branch and present the restore with only the indistinguishable stale replica.

### F-D442-02 — High, blocking: disabling replication makes surviving copies disappear from deletion accounting

**Location:** D4 §12.6, lines 522–526; §14.5, line 670; evidence C-12.6-30 and BK-5.

**Counterexample:** X exists on the primary and synchronous secondary. No portable archive has been made. The secondary becomes unreachable; the owner disables replication and deletes X locally.

The new surface rule includes the mirror and standby only while replication is enabled. No disable operation destroys their existing bytes. Nevertheless, their exclusion permits local purge to finish and, with no archive history, permits `complete` while the disabled secondary still holds X.

The converse inconsistency remains in §12.7, line 536: its purge scheduler unconditionally waits for mirror acknowledgement and checks standby replay. Following that paragraph literally prevents archive-only purge from completing.

**Bounded repair:** Separate active replication duties from the inventory of retained copies. Disabling replication stops new synchronous obligations; it must not erase existing copy obligations. Retain disabled/unreachable copies until a defined removal or attestation exit. Make the purge scheduler mode-aware without losing those residuals. Test disable–delete–reconnect and disable–delete–permanent-loss trajectories.

### F-D442-03 — High, blocking: target reconciliation does not establish completeness of the lost copy inventory

**Location:** D4 §14.5, lines 701 and 717–721; §12.6 completion, line 524; evidence BK-5; profile P-14.

**Counterexample:**

1. Archive A knows target T.
2. After A, T receives archive B containing X, then a clean replacement C. T retains B as a provider-held version with retention `unknown`.
3. The primary and newer inventory are lost.
4. A is restored. The owner correctly names T as every target used since A.
5. The ordinary target listing shows C, but not provider-held B.
6. Cleanup removes every listed copy. Reconciliation closes, allowing `managed_complete`, although B remains.

F629-01’s target-use distinction is repaired, but naming every target is not equivalent to enumerating every retained version, trash item or inaccessible copy there. The text also separates the closing `reconcile --targets` command from `inventory --rescan`, without defining a durable completion condition for failed or incomplete scans.

**Bounded repair:** Keep reconciliation unresolved until the relevant inventory has been durably established, or replace the unknown interval with explicit per-target residual entries. A successful active-file listing must not clear unknown provider-held copies. Specify failed-scan behavior and replayable reconciliation state, including the named targets and the basis of closure. Add a lost-inventory case whose hidden provider copy is absent from ordinary listings.

### F-D442-04 — High, blocking: R-22 does not preserve the earlier archive during a non-atomic replacement

**Location:** D4 §14.5, lines 689–692; R-22, line 914; evidence BK-2.

**Counterexample:** Old archive O occupies the final name. New archive N is uploaded and verified under a temporary name. A backend implements replacement by deleting O and then moving N. It deletes O; the move fails or the process crashes.

Keeping N at its temporary name preserves a recoverable new copy, but O is no longer intact. This violates core §12.7’s explicit failed/interrupted-backup guarantee and BK-2’s oracle that the earlier archive remains `current` and restorable.

BK-2 crashes **before** the move; it does not exercise the destructive intermediate state inside it.

**Bounded repair:** Specify a publication protocol that retains O until the replacement is durably published and recoverably recorded. An adapter unable to provide that protocol must not claim the contract. Extend BK-2 to fail after destination removal, during publication, and before inventory acknowledgement. Discovery must validate complete archives and reconcile their identities and states, not merely find a valid signature.

### F-D442-05 — Medium, repair before acceptance: archive key closure is incomplete

**Location:** D4 §14.5 steps 2–3, lines 674–675; §15, lines 740–748; §5.2 key inventory; profile §3.6.

**Counterexample:** An archive exports the explicitly enumerated scope keys, log key and key inventory. The primary and local KMS are destroyed. The owner restores using the kit, which contains only the recovery private key, signing **public** key and instance identity.

The signing private key is neither explicitly exported nor represented by the listed key-inventory kinds. The restored instance can verify the old archive but has no specified way to sign the next one under the restored configuration. Generating a new signing key would require a defined kit/trust transition.

The snapshot also protects database visibility, not the lifetime of external objects or KMS versions. A payload can be purged before step 2, or an obsolete wrapping-key version retired before step 3. Immutability means unchanged bytes while present; it does not mean continued availability.

**Bounded repair:** Enumerate all state needed to resume backup after restore, including the signing key or an explicit signing-key replacement procedure. Define snapshot-scoped retention or fail-closed handling for disappearing payloads and key versions. Never publish an incomplete archive as a success. Test concurrent purge/key rotation and a restore followed by creation and restoration of a second archive.

A post-cut correction or redaction can also introduce a replacement payload and key absent from the snapshot. Existing missing-reference rules can represent that loss safely; they do not make the restored result record-for-record equal to the original cut after replay. The evidence must distinguish loading the cut from applying later restrictions.

### F-D442-06 — High, blocking: containment conflicts with capture and refusal contracts

**Location:** D4 §14.6, lines 728–730; §§8.2–8.3, lines 240–248; §9.2 processing paragraph; §7.2, line 213; profile §3.3 processor binding; evidence BK-3/BK-4.

**Processor counterexample:** Restore an archive after the language identifier was removed from eligibility during the lost interval. Before review, the owner captures new text. Section 14.6 says capture commits “as usual,” while §8.3 requires language tags from the local identifier and §9.2 classifies language identification as processing through a processor. The profile binds that identifier as a processor.

Running it violates containment. Refusing capture violates the promised minimum service. The D4 text does not specify the processor-free `und` path discussed in the 6.29 review.

**Refusal counterexample:** A newly opened owner-agent session lacks `read` on a restricted target. The target is in a contained scope. Applying §14.6’s blanket `scope_contained{restore_id}` response distinguishes this existing unreadable target from an absent one, contrary to §7.2.

**Bounded repair:** Define processor-free capture and query handling during containment, with honest language/processing coverage and deferred processing after exact-binding approval. Apply ordinary visibility checks before exposing a containment diagnostic; callers without the necessary visibility receive the indistinguishable refusal. Test the language identifier as well as embedding, and compare absent/unreadable targets for owner-agent sessions.

The explicit prohibition on both local and nonlocal processors, the restriction to deterministic core rebuilding, and the separation from D-150 containment are otherwise sound directions.

### F-D442-07 — Medium, repair before acceptance: backup administration requires a mode the slice says does not exist

**Location:** D4 §4.4, line 118; §14.5, line 666; §17, line 787; §20; evidence BK-8.

**Counterexample:** The owner attempts to enable archives. Sections 14.5 and 17 require direct entry in administrator mode; §4.4 says there is no administrator mode in this slice. The command/state contract supplies no concrete transition by which the owner enters the required mode. Treating every direct-entry command as administrator mode would also defeat BK-8’s outside-administrator-mode negative control.

**Bounded repair:** Reconcile the slice boundary and specify the minimum administrator-mode entry, scope and exit behavior needed for backup and restore. Keep agent sessions excluded. Bind automatic backup authority to the resulting owner configuration, and give BK-8 an executable distinction between its positive and negative cases.

### F-D442-08 — High, blocking: evidence 1.44 contains an impossible preservation oracle and overstates several clause discriminators

**Location:** Evidence §4.13, especially BK-1–BK-4 and BK-8; Appendix B C-14.4-22, C-14.5-6, C-14.5-9 and C-15-14; F-MODE.

**Concrete impossible oracle:** BK-3 writes a coordination `blocker` after A, loses the machine, and in branch (i) retains only the local recovery log in addition to A. Its oracle requires that blocker to survive. D4 §14.1 does not log coordination records or their payloads. Calling a blocker “objection-like” does not give it the recovery semantics of a later-slice objection. A conforming implementation cannot recover those lost bytes.

The following plausible wrong implementations also escape the stated new trajectories:

| Case | Discrimination assessment |
| --- | --- |
| **BK-1** | Signature/key/digest negatives are useful. No trajectory restores over a newer live instance, despite C-14.4-22 claiming coverage. `archive.after_snapshot` is declared but unused. The case does not establish concurrent cut/payload/key closure or backup after restore. |
| **BK-2** | Covers prepublication failures. A backend deleting O inside the move survives the specified pre-move crash test. No concurrent capture demonstrates nonblocking archiving. |
| **BK-3** | Exercises lost restrictions and processor admission, but has the impossible blocker oracle and must specify exactly which evidence survives the disabled-replica branch. |
| **BK-4** | Checks useful owner service and D-150 separation. Its non-owner credential and multiple-scope trajectories require an explicit fixture extension beyond the slice’s one-human/one-personal-scope contract. It omits the owner-agent indistinguishability comparison. |
| **BK-5** | Correctly adds F629-01 branch (b) and a separate truthful `--none` control. It does not cover invisible provider versions, interrupted reconciliation or disabled replicas. |
| **BK-6** | The healthy online-only negative control is useful. It needs crashes during disable/resynchronization and must distinguish configured enablement from synchronized effective protection. |
| **BK-7** | Checks privacy markers and trigger behavior. It does not demonstrate that ordinary commits progress during a stalled archive. |
| **BK-8** | Checks authority and recovery-key rotation in principle. It does not inspect storage for the recovery private key or verify signing-key continuity after machine loss. |
| **BK-9** | Tests selected local-log crash paths in archive mode. Destroying a `none` instance does not test ordinary process-failure durability in that mode. |

S-6 scans deletion-surviving records for fixture content; that is not a discriminator for storing the recovery private key in an otherwise unrelated local file. C-15-14’s coverage claim therefore exceeds its cited stimulus.

The claimed `[replica]` marking is also incomplete. F-MODE names selected cases, but the case rows were not systematically marked. C-2’s mirror branch is omitted from that list; T13(d)/(g) also need an explicit mode assignment. T84 has an explicit replica setup, which is useful, but does not repair the rest of the matrix.

**Bounded repair:** Correct the impossible oracle without introducing fake recovery payloads. Add the missing stimuli and assertions, make fixture-only scope/principal extensions explicit, and assign modes per branch. Update Appendix B to describe actual designed coverage. The future clause-mutation campaign is a backstop; it does not make an absent present-day stimulus sufficient.

### F-D442-09 — High for the egress conflict; otherwise medium: profile 0.48 is not internally reconciled

**Location:** Profile §2 recovery row, line 33; §3.1 network exposure, line 43; §§3.5–3.6; §6 introduction and P-13/P-14, lines 119–134.

**Counterexample:** The pilot follows §3.1’s qualification rule, denying all outbound connections except the secondary node and KMS. Its archive-mode cloud upload is denied. Allowing the upload violates that same binding.

Other inconsistencies affect qualification:

- Section 2 still restates unconditional single-node/site guarantees from the older core while §3.5 chooses archive mode.
- Section 6 still says P-8 needs the secondary node, despite rebinding it to the local store.
- P-13 imposes a four-hour archive restore target without identifying it as an additional proposed instance target; core 6.29’s stated four-hour recovery row is conditional on online replication.
- P-14 says observed retention becomes the target’s retention statement. A bounded observation cannot establish a maximum provider-retention period or physical erasure.

For example, observing a version disappear from a listing after a test interval does not establish that all copies under that account’s policies expire within that interval. Google’s primary documentation distinguishes purgeable revisions from revisions retained indefinitely and warns of limits in revision listings. [Google Drive revision documentation](https://developers.google.com/workspace/drive/api/guides/manage-revisions)

**Bounded repair:** Reconcile the egress allowlist and recovery/probe rows with the selected mode. Mark any additional restore-time target as proposed. Separate observed visibility from a provider-stated, account-applicable retention policy; preserve `unknown` when no defensible bound is available.

### F-D442-10 — Low, nonblocking by itself: the signature’s substitution claim needs qualification

**Location:** D4 §14.5 outer signature, line 681; §14.4 archive validation; §15 recovery kit.

**Counterexample:** A provider replaces current archive B and its signature with older genuine archive A and A’s valid signature. Verification succeeds. Likewise, possession of the signing private key permits creation of a new valid signature; it need not confer the recovery private key.

**Bounded repair:** Say that the signature authenticates the signed archive bytes and identity under the trusted signing key; it does not prove freshness or survive signing-key compromise. Require agreement among the outer identity, encrypted manifest, expected instance and kit, and disclose the chosen archive’s cut before confirmation. Keep rollback handling tied to surviving latestness evidence and the unproven branch.

This is principally a claim/disclosure repair. It does not show that Ed25519 or age is unsuitable.

## 4. Checks that succeeded and remaining conformance limits

### Exact change-map replay and scope

I applied every `Was` → `Now` replacement sequentially in memory. Every old passage occurred exactly once at its application point.

| Replay | Replacements | Result |
| --- | ---: | --- |
| D4 0.41 → 0.42 | 43 | Byte-identical |
| Evidence 1.43 → 1.44 | 26 | Byte-identical |
| Profile 0.47 → 0.48 | 14 | Byte-identical |

No unrecorded byte changes were found. The changed material concerns backup, restore, deletion, their authority/status/configuration surfaces, evidence and revision metadata. I found no unrelated semantic expansion. Exact replay establishes custody, not correctness or complete integration with retained clauses.

Appendix B’s arithmetic is correct:

| Status | Count |
| --- | ---: |
| covered | 656 |
| structural | 30 |
| not-testable | 22 |
| later-slice | 3 |
| owner-blocked | 3 |
| **Total** | **714** |

There are 714 unique inventory identifiers and 42 added rows. F-D442-08 concerns the meaning of several coverage assignments, not these counts.

### Cryptography and provider statements

The age X25519 recipient is compatible with unattended public-key encryption while the owner retains the private recovery identity. Its format wraps a file key using the recipient public key; the writer does not need the private identity. [age format specification](https://github.com/C2SP/C2SP/blob/main/age.md)

The separate signing public key in the owner’s kit supplies an external verification anchor, provided the verifier does not replace that trust anchor with one supplied by the archive. F-D442-05 concerns recovery of the writer’s signing capability; F-D442-10 concerns freshness and compromise limits.

A valid MAC chain is not an anti-rollback witness. Anyone possessing the log authentication key can manufacture authenticated entries; that includes a recovery-key custodian who decrypts an archive containing that key. Core §12.7 places such custodians inside the trusted-operator boundary. This is a trust assumption to disclose, not evidence of protection against a malicious trusted operator.

The three named hard-delete options are documented. Their existence does not qualify the exact replace operation or eliminate every provider-held copy. [rclone Google Drive](https://rclone.org/drive/#drive-use-trash), [rclone OneDrive](https://rclone.org/onedrive/#onedrive-hard-delete), [rclone MEGA](https://rclone.org/mega/#mega-hard-delete)

Current rclone documentation also supports the shared Google client’s retirement direction, `drive.file`, and MEGA’s optional 2FA input. These are no longer supported solely by the author’s research notes in this review. They remain subject to the version/account binding and unattended-operation probe. [Google Drive setup](https://rclone.org/drive/), [MEGA options](https://rclone.org/mega/#mega-2fa)

Keeping provider retention `unknown` and labeling a sync-client folder as declared are appropriate. Names limited to opaque instance identity and time avoid record names; size, timing, instance correlation and temporary archive identity remain observable metadata.

### Other parent obligations

The candidate expressly preserves lifetime tombstones, distinguishes `managed_complete` from outside-copy assurance, retains D-150 containment, blocks local as well as nonlocal processors, and provides warning/status surfaces. The healthy replica warning control and BK-5’s existing-target branch are substantive improvements.

Those provisions do not close the counterexamples above. In particular, “latest verified archive,” “all copies accounted for,” and “proven restore” need the stronger acquisition and evidence rules identified here.

The Gate 0 split is directionally consistent with optional replication: archive round trip and provider behavior are required for the proposed archive deployment; online-secondary probes qualify that option separately; the bound local key store still needs P-8. This review does not pass those probes or Gate 0.

## 5. Fresh search for recorded tensions

Beyond reading the previous backup reviews, I freshly searched local `workplans/active`, `workplans/archive` and `history` using:

- current and predecessor D1 filenames/revisions 1.20–1.22;
- D2 retrieval identities 1.3 and 1.7–1.11;
- F-31, F-43–F-46 and F-53;
- F62-07, R64-04, SC-I2-01, SC-I3-01 and the summary-failure findings.

I inspected relevant original review passages, D-150, the 6.25 closure ledger, ratification records and semantic history. I also inspected rename-following Git history for D1 1.22 and D2 1.11.

| Recorded tension | Entries inspected and attributed asserters | Consequence here |
| --- | --- | --- |
| **SC-I2-01 / D-150**, startup versus restore | Astra’s increment-2 review raises the accepted-D4 contradiction. Claude’s owner-decision record attributes the direction to Sam. Astra’s increment-3 review accepts the bounded textual distinction while leaving the successor evidence pair NO-PASS on SC-I3-01. Semantic history records subsequent 0.38/1.40 ratification. | SC-D442-01 is a distinct successful-precondition/lost-void counterexample. It does not reverse D-150’s ordinary-startup distinction. |
| **F62-07 / R64-04**, recovery proof and closure | Astra’s 6.25 ledger records closure under synchronous recovery and explicit missing-reference/erasure rules. The 6.27–6.29 reviews reconsider applicability under optional backup. | F-D442-01 and F-D442-03 expose insufficient D4 realization of those obligations. |
| **F-G0-33 / F-G0-37**, D2 §3.4 summary failure | Codex’s 0.8 review raises missing failure stimulus; 0.9 records its repair and raises post-detection containment; 1.0 records that repair in the specification. | Restored/rebuilt summaries must still satisfy these conditions. I found no new defect in D2’s covering-summary rule. |
| **F625-01 / F-D122-01** | Ratification records carry the D2 unit-cell and D1 historical-label debts. | Neither is closed or materially changed by this review. |
| **F629-01** | Astra’s 6.29 review records weaker T177 wording. Claude’s evidence 1.44 claims realization through BK-5(b). | The existing-target distinction is realized; provider-inventory completeness remains separately defective. |

These are content-attributed asserters, not identities authenticated from filesystem accounts.

The native GitHub issue query failed with `error connecting to api.github.com`; no connected GitHub issue tool was available. Native issues, original conversations, unmatched terminology and exhaustive historical disposition chains remain coverage limits. The PEM discovery root is absent.

Supporting records inspected have these computed hashes:

| Record | SHA-256 |
| --- | --- |
| `UPMS_Core_6_27_Astra_Review.md` | `90708919ec7a894aa82b4ed535457e89cf8c4547a862ea8a51586a0d84f62e63` |
| `UPMS_Core_6_28_Astra_Review.md` | `e0f5abf0b4104c8fb12c4de4d5a1fcd3bcbdda97502a7fb9f31f157fc04f3026` |
| `UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md` | `d0712bbcffe62a13c783d9f278e11b731a1980914683235ab499b6b39287b0f0` |
| `UPMS_Slice_1a_Core_Increment_2_Astra_Review.md` | `f34a3ddecd70c751b8822d7ee06149fa9ffc5757a1a785c1af05386cb75f94fd` |
| `UPMS_Slice_1a_Core_Increment_3_D4_0_37_Astra_Review.md` | `366f3c455afa7f116534c98f49c72402607fbb03a87bdc4be42a008b1cbb2e33` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_Gate0_Specification_0_8_Independent_Review.md` | `ddc860429814e68ecf3139ad2a01ace6dd8ae9a9ee7986e5e946c06c8e74ff9f` |
| `UPMS_Gate0_Specification_0_9_Independent_Review.md` | `bc5cd53b267c94a1111b6989785d23110257731085faf709b91e38fe6f5e6824` |
| `UPMS_Gate0_Specification_1_0_Independent_Review.md` | `40db182ec3e9f2102068be5f4fc4eee579b407c93e456826e305f1d074bc8737` |
| `history/SEMANTIC_EVOLUTION.md` — repository-relative | `a4f6ad4ab41f50f7bb54a5b1b7ff82d4d32a6fb929d9e508968a54d9fa574b17` |

No new contradiction in accepted D1 1.22 or D2 1.11 was established within this search. The new Serious Challenge is against their D4 concretization.

## 6. Decision and disclosures

**NO-PASS for D4 0.42 with evidence 1.44 and profile 0.48, conditional on core 6.29 and retrieval annex 6.28.**

Parent ratification would not resolve this verdict. The decisive counterexamples include:

- replay committing a request whose terminal void outcome was lost from the snapshot;
- a stale replica satisfying the specified proof predicate;
- disabled replica copies disappearing from deletion accounting;
- lost provider-held copies disappearing through incomplete reconciliation.

The specification, evidence and profile require separately identified revisions and review. No frozen input should be edited in place.

**Material findings:** SC-D442-01 and F-D442-01 through F-D442-10. Materiality was judged against unauthorized processing or mutation, truthful recovery/deletion claims, recoverable key/state closure and discriminating acceptance evidence.

**Realized results:** I produced hash comparisons, exact textual-replay results and inventory counts. I reviewed documentary claims about earlier work, but did not inspect their underlying runtime results. I produced, ran or reviewed no realized UPMS backup/restore, cryptographic, purge, provider-retention or performance experiment. This record is documentary review evidence for an authority decision, not implementation qualification.

**Variants:** I compared three predecessor/successor pairs—six specification/profile texts—and evaluated the alternative failure trajectories described above. I executed no product variant, model search, parameter sweep or held-out evaluation. Earlier authors’ complete selection histories were not reconstructed.

**Persistence and authority:** This response is the review record designated for terminal capture. I wrote no files and left unrelated workspace state unchanged. The findings do not ratify a parent, pass Gate 0, authorize implementation against the candidate, or qualify a deployment. Memory supplied review-process guidance only; substantive findings use currently inspected records.

