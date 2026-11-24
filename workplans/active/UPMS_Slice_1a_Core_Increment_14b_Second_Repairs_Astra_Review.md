# UPMS Slice 1a-core Increment 14b Second Repairs Review (Astra)

## 1. Reviewer, harness and scope

- **Model family/name:** OpenAI; Codex, GPT-6-based. “Astra” identifies the requested review role; the exact backend identifier is not independently exposed.
- **Harness:** Codex, read-only shell inspection and Python standard-library static analysis. No subagents.
- **Date:** 23 November 2026, America/Chicago, per the supplied environment. The request is dated 24 November.
- **Protocol:** SSDP 7.2.1, explicitly assigned by implementation workplan candidate 4.
- **Independence:** Supplementary **same-family review of Sol’s implementation**, not the required outside-family implementation review. Prior reviews and the repair rationale were read; this review is not blind.
- **Candidate:** `fb806a63f81a9a414e83e23b131a1565d04b8199`, immediately following `ac3de1756c576cfa4cd4e8ca44db34c483bcf292`. No tracked differences from that commit were found under `src/upms` or `tests`.

No files were written, created, renamed or deleted. No tests, product programs, database operations or mutation executions were run.

## 2. Files and hashes checked

**All 24 supplied hashes match.** Hash checking establishes package identity, not exhaustive semantic coverage.

Path abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt14b/src/upms/`
- `T/` = `.dev/wt14b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` | `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Claude_Review.md` | `4b30940479be84f7412d372f4d5ebf0d0efe02338c50daaebf8822314b364308` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` | `052bdb2f86489caa4a9ef357bedfc415481b7277c55a10cbae974d2a891cbf00` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_14b_Repairs.md` | `e7b35d87374305705c1176cb56d5715d3f8e1d85e16472352f9e4ea00d4395ca` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Repairs_Claude_Review.md` | `a1612410c33382857a973af5e5219506c5d15efb4dc36349aec0e000dbd8310e` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Repairs_Astra_Review.md` | `66ee6e52a9f3c3358b561e4d1f8a0edef41fa445a3154f01825de8b00a5333d5` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s14br2/brief.md` | `6981dc0bc089a3ffd004199962a251fdd8ef3af097309ef1efb38161abd11e4b` |
| `.dev/runs/s14br2/report.md` | `741f136b68f720f7d75d8ad40337943844e35e20f8096ae6a215cea45ce5807f` |
| `S/README.md` | `dd2adaacdbf3ab86d3ead7666e631a16bd06c550f565d742d7df3f743640d969` |
| `S/backup.py` | `07214cc7827434b7a51c4ac2b6316f52974e90ee28b05644fd71e1dfdfb02176` |
| `S/deletion.py` | `a73abdd83cc5bda82466ffa29b37ffcd80853136c978f29acae98a28b0e6e31f` |
| `T/README.md` | `fe1cd067880d849afed12f1e4e411099fcc4cb5a9a3c4a368a0d7c01706be917` |
| `T/review_mutants.py` | `d4df597dd19aadc0e55cf8408ae3a79c070cd83912e4ec6615bf606f08a97c6d` |
| `T/test_archive_ops.py` | `96d6c4033a88bd079c3c8008acf5fbcaf35a83d9a0816c708fc11935d9dba7e4` |
| `T/test_deletion.py` | `4b23513200b6eeb1744b870d0d6e0590a482e4a577aa01eeed2a6823620b1100` |
| `S/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `S/daemon.py` | `ff19cfb62e07d029c9163ff4e393faaa32fa5bf8e770865063d679d0c64e8361` |
| `S/reconcile.py` | `36232702167a8a173a4205617a4d5c4bf28adf62663e6be83344e3088ee7a15a` |
| `S/archive_ops.py` | `2271f3cda750864b081ff706e94b4862ad2c7de4e7c862557d190d3837c382b5` |
| `S/cli.py` | `5aa27864c1878707cd4ba47aa79fcf63ffa61bb196b040d92587f537eb4f1bdc` |

Additional authority and evidence files hashed:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `.dev/logs/wt14b_mod4.log` | `129c9472b484d9445d50ad05efac8086f0ee035a19743a0ce92e636ab32c8a75` |

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE is established.**

**SC-I14AR-C01 remains open:** continued archiving can keep carrying pending wrapped keys and therefore keep destruction held. This repair releases the attested copy’s hold; it does not solve that separate policy question.

SC-I12C-01, SC-I14A-A01 and SC-I13A-A01 retain their pending status. No owner ruling or implementation acceptance is inferred from this review.

## 4. Disposition of F-I14BR-A01 / N-1

**Closed in the inspected implementation, subject to the execution conditions below.**

The direct `failed → attested_destroyed` transition repairs the identified defect without adding an intermediate state.

| Question | Inspection result |
| --- | --- |
| Can a failed possible copy exit? | `deletion.py:850–854` admits `failed` with `may_exist=True`, without restricting the failure reason, attempt outcome or closure classification. Both unavailable-target and `ownership_unproven` paths qualify. Ordinary deletion association, owner authorization and completed-live-purge prerequisites remain. |
| Is canonical inventory changed? | `deletion.py:870–876` sets `state='attested_destroyed'`, `exit_basis='attested'`, `may_exist=false` and the state time. It preserves failure, attempt, attempt time, claims and closure. The deletion attestation is appended in the same transaction. |
| Do deletion and key holds agree? | `deletion._copies` uses canonical inventory for archives; `copy_state` checks `may_exist`. `keys._archive_copies_holding` selects only archive rows with `may_exist`, and `destroy_retired` uses that result. The attested row therefore ceases holding both consumers. Other copies, staging, unresolved reconciliation and KMS availability can still prevent progress. |
| Does replay reproduce it? | Live application calls `apply_decided`; committed restore replay also calls that handler. The same inventory update and attributed attestation are restored. The new replay fixture checks both. |

The original counterexample now has an exit: failed publication leaves possible bytes; the owner removes them and re-authenticates; attestation updates inventory; subsequent purge processing can release this copy’s deletion and key holds.

### Managed-copy and authorization checks

**No managed-copy bypass through `failed` was established.**

- `staged`, `verified` and `current` still receive `forbidden{managed_copy}` directly.
- `backup.TRANSITIONS` permits no `current → failed` transition.
- Publication abandonment and recovery can move staging states to `failed` when cleanup cannot establish removal. Those are the abandoned possible copies this repair must cover.
- Shutdown timeout skips copies with terminal attempt outcomes and cancels further controlled writes before recording unfinished attempts.
- Archive-copy writes check the actual prior inventory state. A stale recovery write cannot silently overwrite an owner’s completed attestation using an obsolete `failed` precondition.
- Adding the owner transition outside the recovery-service transition table is appropriate: `backup.py:107–109` now explains that separation.

**No live re-authentication bypass was established.** `daemon.py:772–776` calls `_backup_reauthenticate` before dispatching every `attest_copy`, independent of inventory state. That helper requires direct CLI entry, no session, the owner’s credential and a nonempty bounded reason. The operation also checks the recorded owner identity.

Committed replay does not prompt for fresh credentials; it reproduces the already-authorized historical decision. That is distinct from admitting a new live attestation.

Attestation remains an owner assertion of destruction, not measured proof that remote or disconnected bytes have disappeared.

## 5. New findings

**None.** No new concrete implementation counterexample survived the inspected paths.

The earlier limits remain limits rather than newly repaired behavior: I-145’s attestation-only handling of untracked names, I-154’s tenant-wide conservative holds, and I-155’s inability to restore `unreachable` protection merely from a later listing. The broader pending owner rulings and deferred qualification work remain open.

### Tests and mutant

The three additions target the repaired claim:

- `test_BK5_failed_publication_attestation_releases_deletion_and_key_holds` drives real publication through a target-boundary failure after writing bytes. It verifies the failed inventory hold, owner attestation, preserved inventory history, key destruction and `managed_complete` with the standing outside-copy notice.
- `test_BK5_ownership_unproven_copy_exits_after_owner_removal` damages the ownership header, verifies the retained remnant, removes it as the owner, and exercises the same hold-release assertions.
- `test_BK5_failed_copy_attestation_replays_after_restore` records the failed copy and attestation after the source archive’s cut, restores with the surviving log, and checks the inventory exit, preserved metadata and owner-attributed attestation.

The replay fixture constructs its failed row through the real inventory operation; it does not reproduce shutdown transport failure. The two publication fixtures supply the complementary failure-path coverage.

The new mutant, `c14b_failed_copy_attestation_leaves_inventory_held`, removes only the failed-state branch from the inventory update. Admission can then succeed while inventory remains held. Each named test compares the resulting inventory with `attested_destroyed`, so the mutant targets the actual defect rather than a setup detail.

The retained managed-state test covers all three forbidden states. Existing authentication negatives exercise the common command-admission path; the new failed-copy tests do not separately repeat those negatives.

Read-only AST and literal inspection found:

- **627 mutant definitions**
- **41 `c14b_` definitions**
- **0 invalid anchors**
- **0 missing intended test methods** for the `c14b_` mappings

These are structural results, not mutant kills.

## 6. Decision

**PASS for increment 14b within its stated scope, conditional on the outstanding runs and every `c14b_` mutant being killed by its intended test.**

This verdict covers the second repair and its interaction with the retained first-round repairs. I checked the complete second-repair diff, relevant core §12.7 and D4 §§12.6, 14.5 and 15 requirements, live authentication, managed-state transitions, canonical inventory ownership, both hold consumers, replay routing, documentation, new tests and mutant targeting.

Execution evidence remains qualified:

| Evidence | Observed status |
| --- | --- |
| Full suite at `ac3de17` | Inspected log summary: 663 tests, OK, 10 skipped. |
| Unix run at `ac3de17` | Inspected log summary: 431 tests, OK, 3 skipped. |
| Affected modules reported at `fb806a6` | Inspected `wt14b_mod4.log`: 257 tests, OK, 2 skipped. |
| Current Unix run | No terminal summary in `wt14b_unix3.log` at final inspection. |
| All 41 `c14b_` intended-test kills | Unverified. |

Commit attribution for these execution logs follows the supplied request; their launch provenance was not independently reconstructed. The full-suite result at `ac3de17` is not a full-suite result for `fb806a6`.

This conditional technical PASS does **not** establish completed verification, outside-family review, case closure, Gate 1a-core acceptance or deployment qualification.

## 7. Closing disclosures

**Material findings.** No new material finding. F-I14BR-A01/N-1 is repaired in the inspected source. The carried challenges and missing execution evidence remain as stated above.

**Realized results and null envelope.** I produced hash and static-analysis results and reviewed reported development results plus log summaries. I ran no product experiments. Examination covered the repair’s custody transition, authentication, hold accounting, replay, tests, mutant definitions and relevant authority. Materially unexamined were live execution of these trajectories, actual mutant kills, concurrency stress, real signal/provider shutdown, provider-side persistence, pilot-scale P-9/T168, deferred replica/restore branches and erasure qualification. Materiality was assessed against truthful custody, authorized exits, recoverable history and consistent hold release.

**Variants.** I compared two source revisions, `ac3de17` and `fb806a6`. Structural analysis examined 627 mutant definitions, including 41 increment-specific variants; focused semantic inspection covered the new mutant and relevant retained guards. None was executed. No experimental survivor or parameter setting was selected, and no held-out data was used. Earlier implementation trial history was not reconstructed.

**D1/D2 tension search.** This decision rests on D3/D4 custody contracts, not a new assessment of D1 formulation or D2 retrieval validity. For context, I searched the local D1 1.22 and D2 1.11 ratifications, their named review records, semantic history and owner questions 11 using revision and finding identifiers. The inspected records retain:

- **F-D122-01:** D1 1.22 §0.1’s predecessor-label defect. The Codex/OpenAI reviewer records it as nonblocking editorial residue; the owner ratification recorded by Claude carries it to the next revision.
- **F625-01:** D2 1.11 §2’s omitted model-token unit for `X_mod`. The Codex reviewer records it as nonblocking editorial debt; owner decision D-135 carries it to the next D2 revision.

Neither finding is closed or reclassified here. External native issues and the complete predecessor history were not searched; this is not comprehensive D1/D2 tension clearance.

Memory supplied review-boundary guidance only; current candidate identities and relied-on authority were checked locally. This message is the review artifact. Repository persistence remains with the caller under the explicit read-only instruction.

