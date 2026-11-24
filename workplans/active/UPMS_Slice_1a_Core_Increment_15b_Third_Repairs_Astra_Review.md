# UPMS Slice 1a-core Increment 15b Third Repairs Review (Astra)

**Reviewer:** GPT-6-based Codex, OpenAI family, serving the Astra review role. A more specific model identifier is not exposed.  
**Harness:** Codex API agent.  
**Date:** 24 November 2026.  
**Governing protocol:** SSDP 7.2.1, explicitly bound by workplan candidate 4.

This is **supplemental same-family review of Sol’s implementation**, not the required outside-family review. It is informed by the preceding reviews and is not blind.

**Subject:** `986644839b3e93c86b0fc5d2d5deee23ab451fdb`, compared with parent `314b7588e1967b7706690b405cbd70a2e68226e0`. The tracked worktree matches HEAD.

No files were written, created, renamed or deleted. No tests, mutants, product programs or database commands were executed.

## 1. Files and hashes checked

**All 30 supplied hashes matched, including a final recheck.** Changed source and tests were inspected directly; unchanged documents and modules were read selectively at relevant contracts and call sites.

Prefixes below are literal repository-relative paths:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt15b/src/upms/`
- `T/` = `.dev/wt15b/tests/`
- `R/` = `.dev/runs/`
- `L/` = `.dev/logs/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Repairs.md` | `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Repairs_Claude_Review.md` | `c57bf177b64ea351ee0e80717356f955f6784e04553c2887d40fb4a4d44434b6` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Repairs_Astra_Review.md` | `1615fb39221e5cc107ff1a12073345639b2290ce876b37fc84580855e0caf656` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Second_Repairs.md` | `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Claude_Review.md` | `d55d80afbb285d4d2fa13666a6d0cbec991ee4b186ac5f318a6579ccd82e2c6e` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Astra_Review.md` | `9b996976ddc43e489c9a242c5f6b3229835e629881c90b46c39c6e3e10203c6e` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `R/s15br3/brief.md` | `e9a29a8c33a1c5d26499fa16433fbf20128201e9e00b6d0019987b6c8277d876` |
| `R/s15br3/report.md` | `5043fa1624db59e3d19c42b8d462a878ad9fbee286b69b03e4d9e2f6b34ee940` |
| `S/README.md` | `f87cae69661438a325c1050adea7512243cc8adff51c57ce6080ec2ba779af1a` |
| `S/deletion.py` | `2048e7ff6681652c10b79afc78512bfccdb1620c9adaf0b8dc58f2a647b0c285` |
| `S/keys.py` | `e35618977352b8071fe9310672a529eb57fcf993c2eeb93b42c7f1109db97356` |
| `S/replica_backup.py` | `404c478b172e7d847c53abd1389e2d8e1b3adedb54c8734cb46f639026afb4c9` |
| `T/README.md` | `a3a1b33a25e7cbd0e2ae3b9b4a05f4a6357c4066572ecb9f5679102760ae70fd` |
| `T/review_mutants.py` | `e2db299eaf389c62a84bbcf38ee40aed395d6420ea6c3e2d3596e645e425dbd8` |
| `T/test_replica.py` | `7d7534e8a237bf0dff0ce9cad552597740fc47433ecdd43723fc2f0270b8992f` |
| `S/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `S/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `S/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `S/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `T/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `T/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional bindings checked:

| File | SHA-256 |
|---|---|
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Third_Repairs.md` | `2a2a5b590d529f5a64c59d7012f3dc8061d0da97f422a7038082ba6c8bda8cac` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `S/replica.py` | `5ba38b5508dac98d43a66db23df6e520ed7ea3987ec23e911880a20f94b1772e` |
| `S/purge.py` | `e58c9f497f3dd2096e2a5121bdb56025c9baedce1bea42f27fdd2bea7a17dbc1` |
| `S/daemon.py` | `048c53254e1375b1d239f22899f73042bab4df8c455d38d3117db674ec6cda03` |
| `L/wt15b_mod4.log` | `a7fd2d28a3d80ff837d6eb15c11547b9f1a10472360c533edccefa2ca26f1efd` |
| `L/wt15b_suite2.log` | `00ec57117f90d9b3213e4d468bbc7f9d6b6e72a45534b4a0d0f5b921ceebb9de` |
| `L/wt15b_unix4.log` | `2194ebbead2db0860f6d64f890a97ca1a234b5560eef14fdd70b686263ef16be` |
| `L/wt15b_unix5.log` — incomplete snapshot | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |

## 2. SERIOUS CHALLENGE

**SC-I15B-01 remains sustained and open with D4, merged with SC-I14AR-C01.** Successive physical bases or WAL can preserve pending wrapped keys before preceding copies rotate. Conservative inventory keeps those holds but does not establish eventual completion during continuous backup production.

The implicated contracts remain D4 §§5.2, 12.6, 14.3 and 15, constrained by core §§12.4 and 12.7. Owner Questions 11 §9 records alternatives and a recommendation, not a decision. Excluding pending keys from logical archives alone would not settle physical cluster-page and WAL containment.

This remains a disclosed development limit for this bounded review. **No new upstream Serious Challenge is established.** The blocking finding below concerns D4 implementation under a finite residual-file and listing-failure scenario.

## 3. Disposition of round-three findings

“Closed by inspection” does not mean execution-qualified.

| Finding | Disposition | Basis |
|---|---|---|
| **R3-1 / F-15BR3-A01** | **Closed by inspection** | The shared predicate now ends the no-deletion-row hold after verified resynchronization. Retirement after verification no longer depends on `unused >= verified`. |
| **R3-2: attestation** | **Identified exit repaired; projection follow-up below** | A bound, reachable, enabled secondary refuses residual attestation. An unavailable target or disabled secondary permits the owner’s deletion-scoped attestation. It does not globally clear custody for other deletions. |
| **R3-2: empty `lost+found`** | **Closed by inspection for successful scans** | Only a nonsymlink directory at the repository root, verified empty by enumeration, is ignored. Nonempty directories and symlinks remain unidentified custody. The directory is included in synchronization before a residual exit. |
| **R3-3** | **Partially repaired; blocking gap remains** | A failed enumeration does not itself record a removal and preserves existing inventory rows. However, it can discard uncatalogued custody and allow dependent decisions to proceed: F-15BR4-A01. |
| **I-168** | **Wording repaired** | The criterion now names persistent database history rather than a commit. This review does not establish that criterion operationally or qualify populated upgrades. |
| **PURGE-M polling change** | **Valid test repair by inspection** | The controller can advance past `purged_live` within one tick. Waiting for `complete` retains the residue assertions and adds absence checks through both stores’ `has_copy`. |

### R3-1: release and retention boundaries

I traced the changed predicate through `inventory_copies`, `destroy_retired`, `custody_window`, `purge.resynchronized`, `Instance.retry_replica` and the committer’s replica transaction.

For keys without deletion-copy rows:

- No verification following the latest disable keeps the hold.
- Verified resynchronization releases that historical hold.
- A later disable selects a new custody window without reusing the earlier verification.
- While enabled, destruction uses the normal transaction path, which checks standby replay before the transaction and confirms replay afterward. The helper’s released hold does not bypass replica admission.
- Other archive, staging and physical-copy holds still prevent destruction.

The new host regression exercises the previously missing ordering: create result → disable → re-enable and verify → retire result → destroy and verify the standby’s destroyed state. The offline regression supplies the unverified negative control. These complement each other; the offline database doubles alone would not establish synchronous replay.

### PURGE-M

`Controller.tick` performs live work and then retirement/completion. `_completion` can therefore observe a deletion newly moved to `purged_live` and advance it before `purge_to` polls again. An exact-state polling loop can miss that intermediate state indefinitely.

The revised test still fails if either young temporary survives, and now also checks that neither store reports a copy. I found no product change concealed by this edit. The predecessor failure log establishes the polling failure, not its internal trajectory; the diagnosis is supported by source tracing and Sol’s reported probe, not independently reproduced here.

## 4. New findings

### F-15BR4-A01 — High, blocking: a failed secondary scan can hide uncatalogued custody while permitting destruction and completion

**Locations:**

- [replica_backup.py:141](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:141), `_secondary_artifacts`.
- [replica_backup.py:241](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:241), `_catalog_secondary`, especially the exception path at lines 245–247.
- [replica_backup.py:229](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:229), `spool_custody`, which yields after that path.
- [purge.py:334](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/purge.py:334), custody-dependent retirement and completion.
- [test_replica.py:1284](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/tests/test_replica.py:1284), the new listing-error regression.

**Contract:** D4 §§12.6 and 15; core §§12.4 and 12.7; I-166’s conservative treatment of unidentified physical files.

**Concrete counterexample — static trace, not an executed reproduction:**

1. Use the fresh two-cluster fixture with archives disabled and a synchronized standby. The secondary repository contains an **uncatalogued residual that may hold U**, such as a recovered backup fragment in a nonempty root `lost+found`. It also contains a validly named bundle directory whose enumeration raises `EIO`. No existing inventory row conservatively covers the residual.
2. This combines input classes already exercised separately by the unidentified-file, nonempty-`lost+found`, and nested-listing-error tests. It requires neither a populated-schema upgrade nor continuous backup production.
3. On a custody scan, `_secondary_artifacts` encounters the residual and sets `unidentified = True`, then encounters the unreadable bundle and raises. Its accumulated result is lost. Encountering the unreadable bundle first has the same outcome.
4. `_catalog_secondary` catches the exception and records only in-memory `last_failure`. It neither records an unknown/residual hold nor communicates incomplete custody to its caller.
5. `spool_custody` nevertheless yields. With U’s live surfaces purged and no other holding rows, `destroy_retired` finds no physical hold and clears U’s wrapped key. `copy_state` can advance the deletion through `managed_complete` to `complete`.
6. The residual remains unexamined and unlisted. Repeating the failing scan preserves that false effective completion.

The failure does **not** manufacture a `verified_removal` entry. It permits an equivalent completion error through omission: “existing holds were preserved” is insufficient when the scan is also responsible for discovering holds.

**Why the new test misses it:** the test replaces `_catalog` with a mock and asserts that only the primary-spool catalogue was called. It contains no durable inventory or deletion/key assertion, and no uncatalogued residual. It establishes continued execution and failure reporting, not complete custody accounting.

**Bounded repair:** make an incomplete secondary scan conservatively represent unknown secondary custody before permitting decisions that require its completeness. The existing target-level `physical_residual` mechanism is a suitable owner; retain discovered artifacts where practical and preserve existing holds. If the conservative hold cannot be recorded, do not permit dependent destruction/completion. Independent primary cleanup may still proceed.

Add a regression combining an uncatalogued residual with a later nested enumeration failure. Assert through the real catalogue and custody consumers that the residual remains represented, the key stays pending, and deletion does not complete. Include an intended mutant that restores the current error-only return.

This is an in-scope custody defect, not merely the existing continuous-backup or deployment limit.

### F-15BR4-A02 — Low, nonblocking: per-deletion residual attestation is absent from the corresponding key-copy projection

**Locations:**

- [keys.py:455](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/keys.py:455), physical-copy projection in `inventory_copies`.
- [keys.py:495](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/keys.py:495), `_attested_unit_copies`, used by destruction.
- [deletion.py:679](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/deletion.py:679), deletion-scoped attestation projection.

**Concrete counterexample — static trace:**

1. Catalogue secondary residual B covering U.
2. Delete U, make the secondary repository unavailable, and successfully attest B for U’s deletion through the newly enabled path.
3. Deletion status projects B as `attested_destroyed`, with `exit_basis = attested`.
4. `destroy_retired` excludes B using `_attested_unit_copies` and can destroy U’s key when other holds have exited.
5. `inventory_copies` still selects B’s global, unbounded row and returns its original state, such as `staged`, without U’s attested exit.

Keeping B’s global row is necessary for other units. The defect is that this **per-key projection omits the applicable attestation**, leaving its apparent custody state inconsistent with deletion status and the destruction decision.

**Bounded repair:** apply the existing subject-specific attestation relation to the key-copy projection, showing the attested exit explicitly or excluding it from effective holding copies. Preserve the global row and other units’ holds. Extend the new attestation test to inspect U’s key inventory and an unaffected unit’s inventory.

This is an inspection inconsistency; it is not evidence of physical erasure or an additional basis for the NO-PASS.

## 5. Tests, mutants and execution evidence

Read-only AST and string inspection found:

- **694 mutant definitions**;
- **40 `c15b_` definitions**;
- **zero invalid anchors** among those 40, applying each mutant’s replacements sequentially in memory.

No mutant tree was created or executed.

The new `c15b_r3_later_result_retirement_keeps_hold` reconstructs the old predicate and its arguments consistently. Its intended host and offline tests target the repaired ordering. The re-anchored `c15b_r2_side_effect_key_loses_standby_hold` targets premature destruction before verification. The existing publication-temporary mutant still targets the revised PURGE-M test.

R3-2 has useful positive and negative attestation cases and per-deletion scope assertions. Its empty/nonempty directory test is appropriately narrow. R3-3’s test has the custody-oracle gap described above. No new R3-2 or R3-3 mutant was added in this diff.

The inspected logs show:

| Evidence | Observed outcome |
|---|---|
| Predecessor full TCP suite, `wt15b_suite2.log` | 721 tests, OK, 40 skipped |
| Predecessor Unix run, `wt15b_unix4.log` | 508 tests, one PURGE-M polling failure, one skipped |
| Repaired module run, `wt15b_mod4.log` | 319 tests, OK, 32 skipped |
| Repaired Unix run, `wt15b_unix5.log` | No terminal result in the inspected snapshot |
| Complete `c15b_` campaign | No completed campaign record established by this review |

Commit attribution for these runs follows the request and repair report; the log endings do not independently establish the source checkout. Sol’s reported offline tests and two targeted mutant kills were not reproduced.

## 6. Decision

**NO-PASS for increment 15b at `986644839b3e93c86b0fc5d2d5deee23ab451fdb`, within its stated scope.**

The decision rests on **F-15BR4-A01’s concrete incomplete-scan counterexample**. It does not depend on the unfinished Unix run or mutant campaign failing.

R3-1 withstands this review. The ordinary R3-2 exit and empty-directory handling are repaired. The PURGE-M polling change is justified. R3-3 preserves known rows but does not preserve conservative custody when enumeration fails before discovery is committed.

After repair, the required Unix outcome and intended-test kills for all applicable `c15b_` mutants remain necessary evidence. This review closes no whole contract case and grants no implementation acceptance, deployment authorization or physical-secondary qualification.

## 7. Closing disclosures

**Material findings.** F-15BR4-A01 is the new blocking implementation finding; F-15BR4-A02 is a nonblocking projection inconsistency. SC-I15B-01/SC-I14AR-C01 remains open. No new scientific-formulation or numerical-method defect was established. No subagents were used. This final message is the authorized review record; repository persistence remains for the review custodian.

**Realized results and null envelope.** I produced hash and source-anchor observations and reviewed existing test-log results and reported checks. I ran no product tests or mutants. Examined: the repair diff, relevant custody, attestation, key-destruction, replay and completion paths, tests, mutation definitions, authority bindings and prior findings. Materially unexamined: runtime reproduction of the new counterexamples, completed repaired Unix results, the full mutation campaign, live upgrades, physical restore, remote-filesystem behavior, timing and deployment. Materiality was judged against truthful custody reporting, justified exits and cleanup after those exits.

**Variants.** I directly compared two implementation revisions, semantically inspected the one newly added mutant and relevant existing mutants, and checked 40 mutation edit sequences in memory. No product variant was executed or selected for delivery. Earlier repair trajectories were considered through their records; the complete upstream trial count and selection history were not reconstructed. No held-out data was used.

**Recorded D1/D2 tensions.** I searched the accepted D1 1.22 and D2 1.11 texts, their ratifications, semantic history, named review records, the core-6.25 closure ledger and local owner records. Searches covered deletion, erasure, recovery, backup and custody, current/predecessor identities, and relevant finding IDs.

- **F-D122-01:** Codex/Astra’s D1 predecessor-label finding remains recorded as nonblocking editorial debt and carried by the owner’s ratification.
- **F625-01:** Codex’s D2 unit-cell finding remains recorded as editorial debt; the Astra ledger records it as owner-decided under D-135, with the defining quantities governing.
- **TE-R09 and R64-04:** the Astra ledger records closure against earlier deletion/history/recovery contracts. Those recorded dispositions do not qualify this implementation.
- **SC-I14AR-C01 / SC-I15B-01:** the current destruction/completion tension is already raised as a Serious Challenge. Claude’s Owner Questions 11 remains a question record, and the implementation README preserves the physical-backup extension.

I found no additional unraised D1/D2 tension bearing on these repairs within that search. Remote native issues and original owner conversations were not searched; no GitHub issue connector was available. The decision relies directly on D3/D4 custody contracts and makes no new judgment of D1 scientific adequacy or D2 numerical validity.

