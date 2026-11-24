# UPMS Slice 1a-core Increment 14a Repairs Review (Astra)

## 1. Reviewer and binding

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Review date:** 23 November 2026, the session’s supplied date; the request is dated 24 November.  
**Governing protocol:** SSDP 7.2.1.

This is the **additional, same-family review**. I share the OpenAI family with Sol, the implementation author. This review does not satisfy the outside-family review requirement.

**Candidate:** `0234f8fd56d6dd4b1b87d415db14454c741e3dd8`  
**First-reviewed baseline:** `f3f68d12aeffbee517bfa746383cf10cb98d969a`  
**Branch:** `upms-increment-14a`  
**Worktree:** `.dev/wt14`, clean at initial and final inspection.

I reviewed the repair delta, relevant assembled paths, contracts, fixtures and mutant definitions. I ran only read-only inspection, hashing and an in-memory structural anchor check. I ran no tests, mutants, application programs or database operations; changed no files; and launched no agents.

**Decision: NO-PASS for increment 14a against current accepted authority, because the explicitly retained hidden-rendering counterexample remains unresolved. Apart from the reserved owner questions, I found no remaining blocking implementation defect in this delta.**

## 2. Files and hashes checked

All **29 supplied hashes matched**, including a final recheck.

Prefixes:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt14/src/upms/`
- `T/` = `.dev/wt14/tests/`

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_14a.md` | `d94c3b9948d4bb831dec9390221056e69bbab0ffe3296c72ffd187835b8dbdfe` |
| `W/UPMS_Slice_1a_Core_Increment_14a_Claude_Review.md` | `90fc5fece33770a9e5dc80a1ac6f48aa9db2e5d0c307cd8b716e03dab4d26f2a` |
| `W/UPMS_Slice_1a_Core_Increment_14a_Astra_Review.md` | `60403408f0ab6e0af752257a8a2eec046083e0a635fe1408400f3a3d9513cc8e` |
| `.dev/runs/s14ar1/brief.md` | `8cd2e3d079f3094c9745259ffd279dba68428a46ead254ef14308ad0ee6d120c` |
| `.dev/runs/s14ar1/report.md` | `b8c9dd9ce0f44f3934ac80a58af3334e72a9d3760042d3bb80014ad3fcb0cd1c` |
| `S/README.md` | `96552441487555f1db8700cd991f7901d771b0b86639a6aa5a67082474ac59c3` |
| `S/authz.py` | `958f9cf63617184e3c8ca87b06dfa7761d090682e181893886859885c8ac65bc` |
| `S/capture.py` | `5c6566c4aa8bd2b43856762140158402f3f646d03a70fb47e4e56652deaa6776` |
| `S/checkpoint.py` | `206622e58cb009039dcae4654c22a435dee26c5ed9713194d63d57ee616d784d` |
| `S/daemon.py` | `62db274d0f4e475771dde47fdc909886c7f3a4bb6b774d0e7634d6ff3a33214d` |
| `S/db/migrate.py` | `a92bd2f106eda82c90791472caa5673e6774e729d1cc81cd44aebb9ae73cee11` |
| `S/db/migrations/0017_deletion_review.sql` | `d3cb6c23ad058cf950c123ea58403225bdcaeac83666101040deabd632198dd7` |
| `S/deletion.py` | `0b38a8d8034333575cee905dd5688f7e11f96455a0d85149ee66fe71892c423c` |
| `S/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` |
| `S/history.py` | `cd83bc621f5015b855a53c3d302675bcf2613d0ceff5b8b36e0326c25c7f1854` |
| `S/keys.py` | `481646bbd6077203b10a3f0825402ae20fe82e3769c2fddd48c21e9f0e92a6fd` |
| `S/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` |
| `S/purge.py` | `3de84180c3d19d52d251ac9bfc3fc7477b5cb9563733b715a120424cacdc1da7` |
| `T/README.md` | `8201d9102cb0c505336084fe00023921822d9a7fe29088a64c7724df6f33733d` |
| `T/review_mutants.py` | `98b68072d93847a8d7e15e6bd061f2cdbc6fc4a599fd938a4b0b41d819c78eb3` |
| `T/test_deletion.py` | `95bed7d227a1deb81310d941d18b56c5378899f008a7544d1491dc5f6ad0753c` |
| `T/test_migrate.py` | `4e4b6c8eba1a3d694146da4e0fc2c0098ee375511db19131ad51f043a4846c55` |
| `S/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `S/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` |
| `S/db/migrations/0016_deletion.sql` | `bb032948e9dca634d37f0d50f94af06f8c9c4cf9839ae743775a1545721d02ee` |

Additional authority and historical-disposition bindings checked:

| File | Verified SHA-256 |
| --- | --- |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |

## 3. SERIOUS CHALLENGE

### SC-I14A-A01 — Narrowed; hidden byte-copy renderings remain unresolved

**Severity:** High, authority blocker for an unqualified conformance verdict.  
**Owner:** D4’s confirmation and rendering policy, constrained by core §12.3 and D1 F-53.

I revise the first review’s disposition for **surviving hidden authored descendants**. Claude’s visible-effects reading is coherent: those descendants are not destructive targets, and comparing their hidden identities adds no confirmation safety. The implementation now follows that reading. Owner ratification remains pending.

The separate **hidden byte-copy rendering** case remains concrete:

1. A requester receives a complete preview for readable source A.
2. Another operation creates rendering H of A, unreadable to that requester.
3. `units()` includes H through `of_revision` or `renders`.
4. The visible preview remains unchanged, but confirmation returns `preview_changed`.
5. The fresh preview still omits H.
6. Confirming that preview purges both A and H.

**Locations:** `S/deletion.py:71–95`, `173–194`, `467–469`, `524–555`; `T/test_deletion.py:283–295`.

The added test deliberately encodes this trajectory: identical visible items, refusal, fresh confirmation, then removal of the hidden rendering. I inspected the fixture; I did not execute it.

This retains the hidden-change signal and leaves the relationship between **the exact set shown and confirmed** and **the units destroyed** unresolved. The repair report correctly exposes that condition. Recording it does not itself reconcile D1 F-53 with the lower-level policy.

**Bounded resolution:** the owner should settle this exact case through D4, explicitly binding how derived byte-copy units relate to the confirmed target set and what confidentiality the confirmation outcome promises. If it is accepted as a scoped limitation, that acceptance must identify the affected guarantee. No broader redesign is requested.

I do not raise a new Serious Challenge or claim that D1 F-53 itself is defective.

## 4. Disposition of the first Astra review

| Finding | Disposition |
| --- | --- |
| **SC-I14A-A01** | **Narrowed as above.** The surviving-hidden-descendant trajectory is repaired under the proposed visible-effects reading. The hidden destructive rendering remains owner-held. |
| **F-I14A-A01 — Later archives ignored** | **Repaired at source level.** `keys.destroy_retired()` now uses `destroyed_position` for archive, staging and non-archive copy intervals. A pending wrapped key therefore remains held by later cuts. `deletion._copies()` also extends status accounting through key custody. |
| **F-I14A-A02 — Checkpoint references omitted** | **Repaired for schema-17 writes.** Capture records all four typed reference families; lifecycle replacement also records them. `_descendants()` includes those edges. Existing pre-17 checkpoints remain an explicitly unsupported discovery envelope. |
| **L-I14A-A03 — Derived-key evidence overstated** | **Narrowed, not fully closed.** The seeded cleanup test is accurately renamed. The new fixture separately exercises a real published E1 segment and its ready marker. It does not establish registry-backed retention, the E2 guard, a full retirement/backup/destruction lifecycle, Tier A or persisted hubs. |
| **L-I14A-A04 — Upgrade and capacity limits** | **Retained and more clearly stated.** Legacy protected-result dependencies remain incomplete. Pre-17 checkpoint edges add another upgrade limit. One segment per step still establishes no size, duration, reserved-I/O or aggregate 24-hour guarantee. |

The two blocking implementation repairs have discriminating fixtures:

- **Later archive:** `test_BK2_post_purge_archive_holds_wrapped_key_after_first_archive_exits` inspects the later archive’s canonical wrapped bytes and exported wrapping key, removes the earlier archive, and checks both continued key retention and deletion status. Reverting the archive cutoff to `unused_position` defeats its assertions.
- **Checkpoint references:** `test_T84_checkpoint_references_are_previewed_and_rechecked` uses direct entry without redundant declarations, covers all four lists, checks initial enumeration and refusal of the earlier preview, then checks surviving checkpoint projections. Removing reference recording defeats its assertions.

These are source-level counterfactual assessments, not observed test passes.

The other repaired findings from Claude’s review are consistent with the brief:

- **F-2:** admission excludes failed and expired work and returns `capture_rejected` with the stated reason.
- **F-5:** link-only renderings survive; source-copy renderings cascade. The owner-held residue is preserved explicitly.
- **F-6:** whole-scope classification uses the readable population.
- **F-7:** the durable preview binding and unique index prevent a second deletion for that preview; repeat confirmation recovers the existing identity.
- **F-8:** due-schedule exceptions are recorded individually, and the daemon logs unexpected exceptions instead of terminating its purge loop.
- **F-10:** distinct commit-time, early-execution and hidden-dependent fixtures and mutants now exist.
- **F-11:** live lookup and tombstone lookup both bind nullable `source_revision`.

F-4, F-9 and the unimplemented workload branches remain stated limitations.

## 5. New findings, migration and regression

**No new blocking implementation finding.** I found no additional concrete counterexample requiring a repair beyond the reserved owner matters.

### Confirmation digest

`S/deletion.py:173–194` binds selected targets, acted-on units, visible rows, effective scope rights, session grants and bulk classification. Hidden surviving descendants and scopes reached only through them are absent.

Preparation, commit and scheduled execution re-evaluate the snapshot. I found no further hidden-dependency input to the comparison, and no demonstrated omission allowing a changed visible row or changed acted-on unit set to pass unchanged.

The rights binding now compares effective rights rather than unrelated permission/configuration revision changes. That is consistent with the proposed reading; it does not establish a general authorization-history guarantee.

### Key destruction

For the inspected `destroy_retired()` paths, I found no remaining route that discards a pending wrapped version while an inventoried, non-exited archive or staging copy in its custody interval remains.

This conclusion assumes the inventory and accepted exit evidence are truthful. It does not establish physical erasure, discovery of untracked copies, or eventual destruction while successive archives continue copying the pending wrapped key.

### Migration 0017

The migration is structurally consistent:

- It opens with `SET LOCAL ROLE upms_owner;` and closes with `RESET ROLE;`.
- Migration 17 is registered in `db/migrate.py`.
- `checkpoint_reference` has tenant-bound endpoint foreign keys, a unique edge identity and a reverse lookup index.
- Existing default privileges give the core access; mutation revocation makes the edge table append-only for that role.
- The table is in `tests/test_migrate.py`’s inventory, with a worker-access denial assertion.
- `CREATE OR REPLACE VIEW` narrows tombstone retirement for insertion links while retaining the correction, replacement and redaction conditions.

There is **no checkpoint backfill**. Old previews and pending schedules require fresh approval under the changed digest. These are documented compatibility limits, not verified upgrade completeness.

### Regression and mutants

I traced the changed paths through capture identity, checkpoint replacement, rendering eligibility and evidence projection, confirmation replay, controller failure handling, key custody and status.

My read-only, literal-AST anchor check found:

**586 mutant definitions; 36 `c14a_` definitions; zero invalid anchors.**

The six added mutants target the intended repair mechanisms. Anchor validity and fixture inspection do not prove their kills. Full-suite, Unix and mutant execution remain pending as the request states.

## 6. Revised readings

“Supported” below means supported by inspection within the stated envelope, not owner ratification.

| Reading | Disposition |
| --- | --- |
| **I-132** | Supported for visible effects and surviving hidden descendants; ratification pending. Does not resolve I-141. |
| **I-133** | Supported. The new early-controller fixture directly addresses the commit-time not-before guard. |
| **I-134** | Supported for the implemented live and tombstone identity paths, including `source_revision`. Adapter-wide and old-backup closure are not established. |
| **I-135** | Unchanged, bounded support. One-segment scheduling is not a resource guarantee. |
| **I-136** | The throttle repair is supported. Capacity and workload qualifications remain open. |
| **I-137** | The later-copy defect is repaired. Logical clearing remains distinct from physical erasure; derived-store coverage remains limited. |
| **I-138** | Unchanged; no new contradiction found in the affected receipt path. |
| **I-139** | Retained as explicit limits, not completed obligations. |
| **I-140** | Unchanged stand-in tokenizer/client limit. |
| **I-141** | Link-only preservation and byte-copy cascading match the implementation. The hidden-copy confirmation policy remains challenged and owner-held. |
| **I-142** | Supported for newly written checkpoints and replacements; no pre-17 discovery claim. |
| **I-143** | Supported for readable-population classification, durable preview reuse and schedule failure recording. Upgrade approval limits remain explicit. |
| **I-144** | Accurate limitation: status does not enumerate other principals’ releases. It does not close the full status contract. |

The split now names the previously missing owners: increment 14’s exit criterion, P-9/T168, X8 and BK-5 at **14b**; Tier A purge at **10b**; replicas at **15**; remaining restore work at **16**. This is acceptable review sequencing. No whole evidence case closes here.

## 7. Decision

**NO-PASS for increment 14a within its stated scope against current accepted authority.**

The concrete basis is the hidden byte-copy rendering trajectory in §3. It is already represented by the candidate’s own fixture. The decision is not based merely on pending runs or on demanding broader edge-case coverage.

**Apart from owner ratification of the visible-effects reading and disposition of its hidden-rendering residue, I found no remaining blocking implementation defect in the repaired delta.** The original later-archive and checkpoint-reference defects are repaired at source level.

An owner-approved scope or policy resolution can remove this remaining authority blocker without reopening the repaired mechanisms. Any subsequent PASS must still be conditional on the full suite, the Unix run and **every required mutant being killed by its intended test**, with skipped and deferred branches accounted for. This review grants no implementation acceptance or deployment authority.

## 8. Closing answers

**Material findings.** The material remaining finding is the narrowed SC-I14A-A01. The two original implementation blockers are repaired; the evidence and upgrade limits above remain. I produced no empirical scientific finding.

**Realized results and null envelope.** I produced hash comparisons and the read-only anchor result. I reviewed the reported PostgreSQL result of 281 tests with five skipped, and Sol’s offline result of 116 tests with 115 passing and one skipped. I did not reproduce either or inspect a complete raw execution record.

The examined envelope was the pinned repair delta, relevant assembled confirmation/custody/citation paths, migration, tests, mutants and governing clauses. Materially unexamined areas include runtime migration, concurrency and crash behavior, the full regression suite, Unix transport, actual mutant kills, large workloads, P-9, physical erasure, external copy custody and complete upgraded-store cleanup. Materiality was judged by authorization, confidentiality, destructive effects, retained evidence and truthful completion claims.

**Variants.** I compared two implementation snapshots, the baseline and repaired candidate, and considered the literal and visible-effects readings. I inspected the six new fault variants and structurally checked all 586 mutant definitions; I executed none. No analysis parameter tuning, held-out reuse or empirical survivor selection occurred in my work. The author’s earlier development history remains reported evidence, not my trial count.

**Recorded tensions against D1/D2.** I rebound D1 1.22 and D2 1.11 to their ratification records; inspected D1 F-53/F-7a and D2 §3.4/§13; searched local active and archived workplans and semantic history using the owner identities, clause names, predecessor references and finding identifiers; and inspected the Core 6.25 closure ledger and relevant prior reviews.

The relevant records are:

- **R-16:** Astra’s closure ledger records it closed against core 6.25 because the preview notice is existence-independent. The first Astra 14a review raised the confirmation channel; Claude’s first review classified the surviving-descendant branch as an implementation defect; the repair brief adopts that reading pending owner ratification. The hidden acted-on rendering remains unresolved here.
- **SC-I13A-A01 and SC-I13B-A01:** the inspected prior Astra records carry their registry-membership and recovery-oracle challenges. This delta neither re-adjudicates nor closes them.
- **F-D122-01 and F625-01:** the owner ratifications, recorded by Claude, carry predecessor-label and unit-cell editorial debts respectively.

I found no new recorded D2 tension affecting this repair. External issue trackers, unpublished discussions and the complete predecessor-review corpus were not examined; this is not an exhaustive tension inventory.

No review file was persisted because this task expressly forbids writes. This message is the review record for the integrator to retain.

