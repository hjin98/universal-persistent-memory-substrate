# UPMS D4 0.49 and Evidence 1.51 Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex read-only shell tools; no subagents or application execution.  
**Date:** 20 November 2026, America/Chicago.  
**Method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-implementation review skill applied.  
**Independence:** Outside the stated Anthropic author family. This review used the author’s explanations and earlier reviews; it was not blind. Cross-family review does not eliminate common-mode errors.

## 1. Files and hashes

All **ten supplied hashes match**. Paths in the following table are under `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` | `03032d80936b74dff2cf67c13075e4927e1cd49327648ce5388b45b801a8f11b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49_Change_History.md` | `95ffe56175982f7be1ad2d7b97f3d4453d1eac1aab239823ab7455a48c704ba6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` | `0c22ace92530029ca4b51b1fb7c9c2ccc8b69f36327e47e2e9b7b6770aa3a533` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51_Change_History.md` | `50d136706e03b60db8b521287f786b16b8df424d2dc5ad457d78c92bc1a9c66b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `UPMS_Slice_1a_Core_Increment_6_Astra_Review.md` | `3f52488351a24acd49070daa9637abc822761278987794b561ed894963437b16` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |

Additional authority bindings checked:

| File under `workplans/active/` | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |

Implementation context, not review subjects:

| File | SHA-256 |
| --- | --- |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `src/upms/restore.py` | `1c035adffb67ba97f1626a13ef8c5cd3f8f96e1004e36393bfb9366610685c10` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `probes/gate0/p13_full_round_trip.py` | `3c517c30a79f17f7d42454ae2524d74e293aef3b353c18cb3e45df6ffec4254c` |

Inspected HEAD: `7874666f4f3079fa1dadda2fbc957b781e06a5c9`.

## 2. SERIOUS CHALLENGE

### SC-D449-01 — High, blocking, D4: credential publication is not reconciled with scratch-restore isolation

**Exact locations:** D4 §14.7, “When” and “Where the secrets go”; §14.4 step 1; §14.5, “Test restore.” Parent: core 6.29 §12.7, “Test restore.” Evidence: BK-1 and BK-11.

**Counterexample:**

1. A live instance authenticates using O₁ and its seven service secrets, stored in their normal provisioned locations.
2. The owner runs `upms restore test` against an archive under the same operating-system account.
3. Section 14.5 runs §14.4 steps 1–3 in a scratch instance. Step 1 now invokes §14.7.
4. Section 14.7 applies to **every archive restore** and directs the new secrets to the owner’s configuration credential file and the services’ provisioned places.
5. At load completion, its prescribed renames replace those files with scratch credentials O₂/S₂.
6. The live database still holds hashes for O₁/S₁. Its clients now read O₂/S₂ and cannot authenticate.

An isolated data directory does not isolate credential files outside that directory. The scratch instance is then deleted, while the live credential files have already changed.

This is a material conflict between the new publication rule and the retained requirement that a test restore change nothing in the live instance. A reader can infer that scratch configuration must also be isolated, but §14.7’s destinations and unconditional publication rule do not state that distinction.

**Bounded repair:** Define credential destinations relative to the restore’s target instance. For a test restore, keep every generated key, pending file and final credential inside the scratch boundary; never publish into live provisioned locations or perform a live cutover. Preserve this isolation on interruption and cleanup. Extend BK-1 to compare live credential files and authenticate all live principals before, during and after successful and interrupted test restores.

**Routing:** D4 reconciliation under the existing D3 isolation requirement. No weakening of core §12.7 is warranted.

## 3. Findings

### F-D449-01 — High, blocking: the bound P-13 equality oracle needs an explicit credential-replacement exception

**Exact locations:** Profile 0.58 §6, P-13 oracle; its ratification §1, “The probe definitions of §6”; D4 §14.7, “What is replaced”; D4 header binding to profile 0.58. Supporting implementation context: `probes/gate0/p13_full_round_trip.py:81–85`.

**Counterexample:** An archive contains a principal row with credential hash H₁. A correct §14.7 restore changes that existing row to H₂. Profile P-13 nevertheless requires the restored instance to match the cut record for record.

The current probe’s explicit comparison exclusions cover `scope.containment`, `session.ended_by_restore`, and the epoch table. They do not exclude `principal.credential_hmac`. A correct credential replacement therefore makes its principal-table comparison fail.

Silently excluding the entire principal table would instead permit changed identities or attributions to escape the preservation check.

**Bounded repair:** Reconcile P-13’s accepted comparison contract explicitly with D-173: compare preserved principal fields exactly, separately verify the authorized credential-hash changes, and require actual authentication with the replacement secrets. Update the affected probe and evidence applicability. The profile’s ratification binds its probe procedures and pass conditions; a D4 header rebind alone does not authorize an unstated exception.

This does not require changing core 6.29’s identity model. It does require reconciliation at the profile/evidence owner before claiming conformance to the bound package.

### F-D449-02 — High, blocking evidence gap: BK-11 tests opaque tokens at the wrong interface

**Exact locations:** Evidence §4.13, BK-11 trajectory, “In every branch, connect with … T₁”; Appendix B C-14.7-5 and C-4.2-5. Contract: D4 §§5.1 and 14.7, “Invalidation.”

**Counterexample mutant:** On the live-instance restore path, replace all credentials correctly but retain the former token-verification key inside the KMS and continue accepting unexpired old snapshot/watermark tokens.

BK-11 connects with T₁ as though it were a credential. That connection is rejected because T₁ is not an owner or service secret—even before the restore. O₂ and the new service credentials authenticate, and the key scan finds no key outside the KMS. The specified connection checks can therefore pass while an authenticated request carrying T₁ at its intended token field still succeeds.

**Bounded repair:** First demonstrate T₁’s validity through its real consumer before restore. After restore, authenticate with the new credential and present T₁ in that same token-bearing API. Require rejection there, with a newly issued token as a positive control. Repeat across the second restore using a token issued after the first restore, rather than testing only the original T₁.

The absence-of-secret scan cannot establish token-verification semantics or use of the intended server key.

### F-D449-03 — Medium, blocking evidence gap: BK-11 does not separate replacement invariants from subsequent authorized changes

**Exact locations:** Evidence §4.13, BK-11 branches (a) and (b), and its common oracle; Appendix B C-14.7-1 and C-14.7-8. Contract: D4 §14.4 step 3 and §14.6, “Restore review.”

**Counterexample:**

1. Follow branch (a): restore, acknowledge and review the scope using O₂.
2. Confirm every restored configuration item without changing its effective value.
3. Section 14.6 still requires the review to commit new `scope_config` and `permission_revision` revisions citing the restore.
4. BK-11’s common oracle then demands permission revisions and grants equal the archive’s by table digests excluding only `credential_hmac`.

A conforming review changes those tables. Equality is appropriate immediately around credential replacement, not indiscriminately after replay, resolution and review.

There is also no specified unresolved operation in BK-11’s initial “capture, archive” fixture. A decision-closed archive can leave nothing for branch (a)’s required `resolve` operation to resolve.

**Bounded repair:** Specify distinct checkpoints:

- immediately before and after replacement, verify that only the authorized credential fields change;
- after replay, compare against the expected replayed state;
- after review, verify the required new revisions and their restore references.

Plant an unresolved operation explicitly, or reference a precise BK-10 fixture, before requiring successful resolution. Separate the proven branch’s expected operations from the unproven acknowledgment/review sequence.

### F-D449-04 — Medium, blocking evidence gap: the startup-order mutant lacks an explicit discriminating schedule

**Exact locations:** Evidence §2.3, `restore.mid_credential_rename`; §4.13 BK-11(d), its common connection sequence and named mutant; Appendix B C-14.7-4.

**Counterexample mutant:** After the owner file has been renamed, startup enables owner authentication before finishing the seven service renames. It then completes all renames before its startup command returns.

A harness that follows “start the restored instance” and then performs BK-11’s connections sees correct final files and successful new credentials. It misses the forbidden interval. The desired oracle states that authentication must wait, but the trajectory supplies neither a connection attempt during that interval nor an independent ordering observation.

**Bounded repair:** Hold startup before the remaining renames, attempt an owner connection using the already-published new credential, and establish that authentication has not been admitted. Release the hold, verify all renames, and then require successful authentication. Alternatively specify an independent event-order oracle at the actual authentication boundary. Assert that the intended overlap occurred.

### F-D449-05 — Low, nonblocking: Appendix B’s summary is stale

**Exact location:** Evidence Appendix B introduction and counts.

**Counterexample:** The introduction calls the inventory D4 0.48 and reports 736 rows, including 678 covered. The actual inventory has **746 rows: 687 covered, 30 structural, 22 not-testable, 3 later-slice, 3 owner-blocked and 1 partial**. The listed status vocabulary also omits `partial`.

**Bounded repair:** Update the revision label, counts and status definition. Retain the explicit statement that inventory status is not execution evidence.

## 4. Other requested checks

### Authorization and parent conformance

Within this slice’s **single-owner built-in directory**, D-173’s route is consistent with the inspected core trust boundary:

- Core §7.3 governs authenticated identities and permissions; replacement need not change either.
- Core §12.7 places recovery-key custodians inside the trusted-operator boundary.
- The kit permits archive decryption and recovery of the archive signing/log keys. Issuing replacement credentials for that restored instance does not establish an additional confidentiality boundary against its custodian.
- Section 14.7 additionally requires the live owner’s re-authenticated confirmation for replacement over a live instance.

The confidentiality argument alone would not establish a general entitlement to another person’s identity. Here the explicit owner decision supplies the recovery authorization. R-26 must remain bounded to this deployment; it does not supersede anonymous-review access rules or authorize a multi-user recovery policy.

Naming D1 1.22 is consistent with its ratification and the D4 0.48 ratification’s reading note. No changed retrieval behavior or new authorship-based assessment was found in the edits. D2 1.11 assigns recovery structures and behavior to D3/D4.

Rebinding profile 0.58 is legitimate as an authority update, but it is **not free of affected evidence obligations**: F-D449-01 remains.

### Credential and crash semantics

The proposed normal machine-loss path supplies the missing conceptual mechanism: generate a fresh verifier key, replace the owner and all seven service secrets, publish them before the owner must authenticate, and preserve principal identities.

The pending-file rule also states useful requirements: an incomplete load publishes nothing; a completed load interrupted during publication must finish publication before authentication. These are realizable requirements. This review does not establish filesystem durability, restart correctness or live-process fencing empirically.

The test-restore destination conflict and the missing startup-order stimulus prevent accepting the package’s present closure claim.

### BK-11 discrimination

| Named mutant | Documentary assessment |
| --- | --- |
| Export server key in an archive | Detectable if the scan examines decrypted archive parts, including decrypted key material—not merely ciphertext bytes. |
| Keep a principal’s old hash | Detected by changed-hash checks and successful authentication with that principal’s new secret. |
| Replace owner credential but omit service replacements | Detected by checks for all seven services. |
| Rename pending file before load completion | The intended invariant is stated; the test should inspect existing destinations at the interrupted boundary and distinguish pending secrets from the next attempt’s secrets. |
| Authenticate during startup before completing renames | Not adequately stimulated as written; F-D449-04. |
| Record a new secret in the restore record | Detected by the record/log checks and scan. |

These are designed discriminators, not executed mutant results. C-14.7-5’s token claim is additionally unsupported for the reason in F-D449-02.

**C-15-16:** Its `partial` status honestly identifies the missing credential-preserving replica/KMS recovery check. It does not establish that path. The note should distinguish **KMS-state-restoring corruption recovery** from corruption recovered through an archive: D4 §14.3 explicitly supports the latter in archive mode, and §14.7 replaces its credentials.

### Change maps

I applied every quoted replacement in memory, sequentially, requiring a unique match:

- D4: **20 edits**, reproducing 0.49 byte for byte.
- Evidence: **14 edits**, reproducing 1.51 byte for byte.

No unlisted byte edits were found. The subjects and maps retained their supplied hashes at the final check. Exact replay does not establish impact closure: scratch restore, P-13 and the inventory summary remain affected surfaces.

## 5. Disposition of SC-R6A-01

**SC-R6A-01 remains open.**

D-173 selects an admissible route, and §14.7 addresses the original missing-verifier counterexample at the design level for an ordinary fresh-instance restore. I do not reject kit-authorized credential replacement.

Closure is not established because:

1. the candidate introduces an unreconciled scratch-publication conflict;
2. its bound acceptance evidence needs the repairs above;
3. neither ratification nor an implementation of the replacement procedure is established by this review.

This follows D-173’s own statement that the challenge stays open until a ratified D4 revision specifies replacement and the implementation builds it. The existing library-level restoration work must retain its declared authentication limitation.

## 6. Decision

**NO-PASS for D4 0.49 with evidence 1.51.**

The concrete D4 counterexample is a test restore publishing scratch credentials over the live credential files. Independently, BK-11 can reject an old opaque token as a login credential while failing to detect acceptance of that token at its actual consumer.

The bounded repair is to reconcile restore destinations and the affected profile/evidence contracts, then review the successor. This decision grants no implementation acceptance, Gate 0 passage or deployment qualification.

## 7. Findings, results, variants and tension search

**Material findings:** SC-D449-01 and F-D449-01 through F-D449-04. F-D449-05 is editorial. No new D1 scientific or D2 numerical defect was established. Materiality was assessed against live-instance preservation, authenticated recovery, authority conformance and whether the evidence distinguishes forbidden behavior.

**Realized results:** I produced hash checks, exact change-map replay results, source-search observations and an inventory count. I prepared this documentary review evidence. I ran no UPMS process, test, probe, restore, fault injection or mutant. I did not review raw P-13 execution records or independently reproduce reported runtime results. The counterexamples are static trajectories.

**Variants:** At documentary level I compared two candidate/predecessor pairs—D4 0.48/0.49 and evidence 1.50/1.51—and considered multiple failure trajectories and mutants. I created or ran **zero executable variants**, used no held-out dataset and selected no empirical survivor. Earlier author trial histories were not reconstructed.

**Fresh recorded-tension search beyond previous reviews:** I searched local active/archive review, ledger, closure, decision and ratification records, plus `history/SEMANTIC_EVOLUTION.md` and `workplans/README.md`, using current D1/D2 names and paths, their recorded predecessors D1 1.20 and D2 1.7, F-31, F-39 and relevant finding identifiers. The discovery pass searched 398 record files and matched 185; this was not a complete review of every match.

The directly inspected records retain these distinctions:

| Binding or tension | Recorded entries and asserters |
| --- | --- |
| D1 1.22 F-39; SC-D121-01 and F-D121-02–04 | Astra’s 1.22 review records closure or substantial closure of the successor counterexamples. The owner ratification, recorded by Claude, accepts 1.22 while retaining F-D122-01’s predecessor-label debt. |
| D2 1.11 §2; F625-01 | Codex’s finding and owner D-135, recorded by Claude, retain the omitted model-token unit as editorial debt; the explicit definition governs. |
| D1 propagation and terminal warrants; TE-R11, TE-R17, V4-12 | Astra’s closure ledger records open scope. Owner D-148, recorded by Claude, defers those capabilities and requires upstream reopening before reliance. Deferral is not technical closure. |
| SSDS exchange; V4-15 | The ledger records the missing mapping; owner D-149 defers it to the integrating slice. No exchange capability is relied on here. |
| R-19, R-20 and F621-01 | The original Astra ledger retains closure gaps. The item-level successor records R-19 closure with D-39 preserved and open R-20 residuals. The later increment-5 closure account reports subsequent documentary disposition/ratification and F621-01’s text repair. I did not independently reconstruct every underlying history. |
| D2/D3 context allocation; SC-P6-01 | The ledger and 6.25 ratification record the owner-decided mode split while retaining operational qualification obligations. This review supplies no such qualification. |
| D1 1.22 F-31; restore incompleteness | Freshly read as the relevant upstream rule: restore must not invent historical knowledge, and missing history must remain disclosed. No contradiction in that rule was established. |
| D4 credential recovery; SC-R6A-01 | The increment-6 reviews retain it as open; D-173 chooses replacement without closing it. Its disposition in this review is stated above. |

Asserter identities follow the contents of those records, not writing-account identity. No additional unraised D1/D2 tension changing this bounded verdict was established.

Native GitHub issue discovery was attempted and failed with `error connecting to api.github.com`; external issues remain unsearched. Original owner conversations and complete historical evidence chains were not accessed. These are coverage limits, not evidence that no other tension exists.

Memory supplied review-format guidance only; current authority and findings were checked against repository files. I created, edited, renamed and deleted no file. This response is the review record for the invoking process to save.

