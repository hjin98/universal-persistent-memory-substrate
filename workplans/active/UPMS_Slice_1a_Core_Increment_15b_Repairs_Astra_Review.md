# UPMS Slice 1a-core Increment 15b Repairs Review (Astra)

**Reviewer:** GPT-6-based Codex, OpenAI family, serving the Astra review role; a more specific model identifier is not exposed.
**Harness:** Codex API agent.
**Date:** 24 November 2026.
**Governing protocol:** SSDP 7.2.1, explicitly bound by workplan candidate 4.

This is **supplemental same-family review of Sol’s implementation**, not the required outside-family review. It is also informed by both first-round reviews, so it is not blind.

The reviewed repair is `75a14a5071ae88d3f0650e3313eed1acb09ca04a`, whose parent is `613b7939ee1586a71169ce4071cc500b6c313bcf`. The tracked subject files match the repair commit.

No files were written, created, renamed or deleted. No tests, mutants, product programs or database commands were executed.

**1. Files and hashes checked**

All **34 supplied hashes match**. Additional authority and evidence bindings follow.

Prefixes are literal repository-relative paths:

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
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `R/s15br1/brief.md` | `3757a1a72bd0cbfee60376467263e157b109a70c457916d117ecdbd5c314e2e5` |
| `R/s15br1/report.md` | `acba144bec396c77258e908c65675be03c988b8a5574ebd294ddabd90f4f771d` |
| `S/README.md` | `10a0da5d7164a0aac9f1d63fa72d55052cd9cb3388cbd1265c73d2e0967d3368` |
| `S/daemon.py` | `048c53254e1375b1d239f22899f73042bab4df8c455d38d3117db674ec6cda03` |
| `S/db/migrate.py` | `46f8527eb1c64258b945fc650782161addc8ad17d287e543bb781d6678a4323b` |
| `S/db/migrations/0018_replica_resync.sql` | `1f5bf64c8d5b6a10d22599d7c0ace12c724c794cd946d5acb3b41e65319fda19` |
| `S/deletion.py` | `e61a7751c02a253bed900c4617a1f819702d40fd9e45668259e47ca58e09938f` |
| `S/keys.py` | `246e82f26d828e92ddbad5d7de06ced9e357e479dc1d66b8689a2883e22fb8c8` |
| `S/mirror.py` | `ec74fb3ed5a72921208f4f492d511305a37bf8c5a67257a3b039c9ed821b4188` |
| `S/objectstore.py` | `a31cfc7ae725a82b0b692fa9eaf9d24ad5b7b07badddb415bb67a434c21171a8` |
| `S/purge.py` | `3817b238e416186aa32a8bfc0e8fddc1df5933405e9c52f57550ccd3d90ea493` |
| `S/replica.py` | `12520780e92b9157fb83076e159474f04def8da9042363a480acea6ae53fc41f` |
| `S/replica_backup.py` | `ae1d123a8cf1fbf237b38c65e955ced3275105b4543e3d1bd48cd2a4c2642510` |
| `S/restore.py` | `6890daf52383e7e9d81504343a4a12627343d21c8e726050acfdc34fed7252e9` |
| `T/README.md` | `c3a3f2ce532c1196bcd6f1fb3956d33b014a0c1ff967d5f1ff32ad618f86dda3` |
| `T/review_mutants.py` | `8987ba61c9e7d049986e8aa12a8d96423faf3e3f7338313bac2bdc11e26dfa60` |
| `T/test_lifecycle.py` | `23c5a765c89af62ac2ea37025562b69fadb9388fe16ff3daa9e8251ce2d184b5` |
| `T/test_migrate.py` | `adc0a7072e30a047de11d62c0d34d79a8bd2ac23141faea509ad80888741afbe` |
| `T/test_replica.py` | `5eef57826ca1db8e79de0bf84a893d07c19efad359f3c155054888efa077ad35` |
| `S/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `S/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `S/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `S/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `T/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `T/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional bindings, read selectively for authority, scope, tensions or reported results:

| File | SHA-256 |
|---|---|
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
| `L/wt15b_mod2.log` | `b2c01b689a6b19c1a72c06fd0ea0b618d3340ede81a14bb112eabb3214ca445d` |
| `L/wt15b_unix3.log` — incomplete snapshot | `5ec1f7e700f37c3d0b2981d04855fc34b94aaa15457b05ca571817442d228f81` |
| `L/wt15b_suite1.log` — baseline run | `544a0af1c31cc0b97ed86fe0aea6b82fac9e06b037af2854c0cf3552d4702e66` |

**2. SERIOUS CHALLENGE**

**SC-I15B-01 remains sustained and open with D4, merged with SC-I14AR-C01.** Its owners remain D4 §§5.2, 12.6, 14.3 and 15, constrained by core §§12.4 and 12.7.

The counterexample still holds: B₀ contains U’s pending wrapped key; B₁ copies it before B₀ rotates; successive backups perpetuate the hold indefinitely even though each individual backup expires within seven days. Conservative physical containment makes this uncertainty visible but does not establish eventual completion.

I-164 and the revised challenge paragraph state this honestly. Owner Questions 11 §9 option (a) must address the physical cluster and WAL, not merely omit rows from a logical export.

This remains an explicit development limit for this bounded review. **No new upstream Serious Challenge is established.** The findings below violate the existing custody contract and require D4 repairs.

**3. Disposition of first-round findings**

“Closed” below means closed by source inspection for the stated mechanism, subject to the required execution evidence.

| Finding | Disposition | Basis |
|---|---|---|
| **F-I15B-C01 / F-15B-A02** | **Partly closed** | Fresh post-disable units now share a conservative custody predicate between deletion and key inventory. The new test forces actual asynchronous replay before standby loss. Existing falsely completed deletions remain defective: F-15BR2-A02 below. |
| **F-I15B-C02** | **Open, documented limit** | I-162/I-164 retain the store-proportional commit-lock work and require repair before P-10 or deployment. This does not independently block the test-host branches authorized by D-184. It establishes no latency qualification. |
| **F-I15B-C03** | **Closed** | `mirror.tombstones` excludes deletions still in live purge states; those objects remain purge debt. Completed-purge objects still require absence. |
| **F-I15B-C04** | **Closed** | The CLI requires a mirror or explicit core-only fixture selection and rejects conflicting combinations. |
| **F-I15B-C05** | **Closed** | A marker equal to the replica head now obstructs continuity; the new test distinguishes `>=` from `>`. |
| **F-I15B-C06 / F-15B-A03** | **Partly closed** | Recognized primary spool files, including named partials, are reconciled while disabled and under exclusion before retirement/completion. Local and secondary exits are separate. Publication residue remains outside this accounting: F-15BR2-A01. |
| **F-I15B-C07** | **Closed within its stated scope** | Both status RPCs expose absence of a nonexpired current cut and the last failure observed by this daemon. This failure record is explicitly process-local. |
| **F-15B-A01** | **Closed for primary and mirror object stores** | Unit-scoped publication temporaries are removed and absence checked; mirror currency and resynchronization use `has_copy`. Physical-backup publication has a separate residual below. |
| **F-15B-A04** | **Closed for conservative base containment** | New bases receive `[0, cut+1)`; migration 18 widens existing finite secondary-base ranges. Deletion and key inventory consume that range. This establishes conservative accounting, not byte-level absence or erasure. |

V-16’s configuration-only timing check remains a disclosed evidence limit. Neither its test nor its mutant measures wall-clock WAL delivery.

**4. New findings**

All counterexamples are **static code traces, not executed reproductions**.

**F-15BR2-A01 — High, blocking: physical WAL publication temporaries survive a verified-removal exit**

**Locations:** [replica_backup.py:81](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:81), `_publish`; `_send_wal` at lines 331–368; `_rotate` at lines 456–479; `_catalog_spool` at lines 165–179.

**Contract:** D4 §§12.6, 14.3 and 15; the repair brief’s requirement to list every possible holding copy and require a verified exit.

**Counterexample:**

1. `_send_wal` inventories segment W and calls `_publish(staged, secondary/W.age)`.
2. `_publish` creates an anonymously named `NamedTemporaryFile` directly in the secondary repository root, copies W’s encrypted bytes and fsyncs them.
3. Kill the process before the temporary’s context exits. On POSIX, `SIGKILL` does not automatically delete these named files. [Python documentation](https://docs.python.org/3/library/tempfile.html#tempfile.NamedTemporaryFile).
4. Restart. A retry publishes or verifies `W.age`, removes the recognized primary staging files and exits primary-spool custody.
5. At retention expiry, `_rotate` unlinks **only `W.age`** and records `verified_removal`.
6. The anonymous temporary remains in the repository root, containing W’s encrypted bytes. Its key remains available through the physical-backup key. No inventory entry now holds that residual.

This fails the copy-exit contract even without claiming that the entire deletion subsequently completes.

There is also an **upgrade variant**: the old `spool()` used this same `_publish` helper. A pre-repair crash can leave an anonymous plaintext WAL temporary in the primary spool. The new catalog recognizes only WAL names and `.partial.<WAL-name>`, so that legacy file remains unlisted.

**Bounded repair:** give physical publication residue an artifact identity and include every associated temporary in reconciliation and durable removal before recording an exit. Handle existing anonymous residue conservatively until verified cleanup; do not infer absence from the final filename. Add process-death residue tests for secondary WAL publication and a populated pre-repair spool, with a mutant omitting residue cleanup.

The object-store tests exercise `.tmp.<unit>.*`; they do not cover this different publisher. This is a repairable custody defect, not the continuous-backup liveness limit.

**F-15BR2-A02 — High, blocking: upgrading preserves false completion and prevents the verified-resynchronization exit**

**Locations:** [0018_replica_resync.sql:3](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/db/migrations/0018_replica_resync.sql:3); [deletion.py:761](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/deletion.py:761); [purge.py:257](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/purge.py:257) and `_completion` at lines 410–430.

**Contract:** D4 §12.6’s truthful completion and disabled-copy exits; the request’s explicit existing-database migration scope.

**Counterexample:**

1. On `613b793`, follow the already-established C01/A02 trajectory: disable a connected standby, create U, let U replay, stop the standby, then delete U.
2. With no other holding backups, the old code records the deletion as `complete` and the primary key as `destroyed`; the stopped standby retains U’s protected fields and wrapped key.
3. Apply migration 18. It creates an empty resynchronization table and widens base ranges, but does not reconcile this deletion.
4. The repaired `secondary_copies` now correctly lists U’s standby with `may_exist: true`.
5. Nevertheless, `_status` still returns **`complete`**: its new downgrade handles only `base` and `wal_segment`, not `secondary`.
6. Ordinary completion processing never revisits `complete` rows.
7. Even after genuine re-enable and replay, `resynchronized` selects only persisted `purged_live` rows. It never records this deletion’s verified standby exit. The later resynchronization boundary does not remove custody for U, which was created before it.

Thus the upgrade can simultaneously report **complete deletion and unresolved standby custody**, and the verified-resynchronization exit remains unavailable for that record. Owner attestation remains possible, but it is not a substitute for the specified verified exit.

**Bounded repair:** reconcile previously completed deletions against newly recognized custody, either during upgrade or through the existing reconciliation path before serving their status. Ensure verified resynchronization processes applicable already-purged records regardless of their stale completion label. Preserve valid prior exit evidence; do not recreate destroyed primary key material.

Add a version-17 populated-database test carrying the original counterexample through migration 18, then check both continued standby loss and successful resynchronization. The added `test_migrate` assertion checks table existence only.

**5. Migration, over-conservatism, T02(c), and evidence**

**Migration 18.** The DDL runs within the migration runner’s transaction, grants the needed core access, and conservatively widens existing finite base ranges. Leaving an unknown historical resynchronization boundary unset is conservative. I found no separate SQL defect by inspection. **Existing-data semantic repair is incomplete**, as F-15BR2-A02 demonstrates.

**No-replica pilot.** I found no new blocking regression in the inspected paths: with no disable history, the custody predicate returns no secondary hold; without a bound backup repository, purge retirement follows the ordinary path. Conservative physical ranges apply to actual inventoried physical copies. This is source-level coverage, not a pilot execution result.

**T02(c).** The replacement poll at `test_lifecycle.py:827` observes a committed successor without acquiring a release right. The test still verifies the exact partial-write prefix, that mutation acknowledgement remains pending, owner-process exit, successful acknowledgement afterward, the aborted right, retained exposure and absence of further output. It therefore retains its intended claim while removing the competing fenceable history read. Runtime stability remains unverified by me.

**Tests and mutants.** The eight added mutants target their stated local repairs. Read-only AST inspection found **32 `c15b_` definitions, with every replacement anchor present exactly once**. This is not a mutation run.

The material coverage gaps are:

- No crash-residue test for physical `_publish`, including legacy spool residue.
- No populated version-17 upgrade test for falsely completed deletions.
- The custody-window helper test does not establish end-to-end resynchronization behavior for those historical records.
- The later-base test checks conservative inventory, not identifiable historical bytes inside the decrypted physical base.
- The controlled WAL spool makes fixed-copy tests finite; it does not qualify the continuously populated archive-command path.

I inspected the reported-result logs: `wt15b_mod2.log` ends with **376 tests, OK, 30 skipped**; the baseline `wt15b_suite1.log` ends with **707 tests, OK, 33 skipped**. The inspected `wt15b_unix3.log` snapshot has no final result. I did not establish the repaired full-suite result or the 32 intended-test mutant kills.

**6. Decision**

**NO-PASS for increment 15b within its stated scope.**

The decision rests on two concrete counterexamples: a physical WAL copy survives its recorded verified-removal exit, and an upgraded deletion remains falsely complete while its standby custody is unresolved.

Both are bounded D4 defects within the requested review. Neither depends on deployment qualification, physical restore assembly at increment 16, or resolution of the continuous-backup Serious Challenge.

The required repaired full suite, Unix results and intended-test kills remain owed. Passing them alone would not close the two uncovered trajectories. This review closes no whole evidence case, grants no owner acceptance and authorizes no deployment.

**7. Closing disclosures**

- **Material findings:** F-15BR2-A01 and F-15BR2-A02; SC-I15B-01 remains sustained. No additional scientific or numerical finding was established. No subagents were used.
- **Realized results and null envelope:** I produced hash, Git-identity and static mutant-anchor results, and reviewed reported execution summaries and the identified log snapshots. I ran no application, migration, test or mutant. Examined: the repair diff, relevant assembled custody/publication/purge paths, migration framework, tests, governing clauses and selected historical records. Materially unexamined: actual crash recovery, PostgreSQL replay, populated upgrade execution, physical-byte recovery, continuous archival, timing/resource behavior, final Unix/full-suite outcomes and mutant kills. Materiality was judged against truthful copy inventory, valid exits and deletion completion.
- **Variants:** I compared two implementation revisions, `613b793` and `75a14a5`, and inspected 32 mutant definitions without executing them. No candidate was changed or selected through experimentation; no held-out data were used. Sol’s reported three implementation snapshots and four executed mutants are prior reported work, not additional executions by this review; I did not reconstruct the full earlier search history.
- **D1/D2 tensions:** The decision relies directly on D3/D4 custody contracts, not a new D1 or D2 adequacy judgment. I searched the local semantic history, D1 1.22/D2 1.11 ratifications, their cited reviews, the core-6.25 closure ledger, Owner Questions 11 and the first-round records for authority identities, recorded challenges and deletion/key/backup tensions. F-D122-01 is the Codex/Astra editorial predecessor-label finding carried by the D1 ratification. F625-01 is the Codex unit-cell finding recorded as editorial debt by owner decision D-135; the ledger retains that disposition. SC-I14AR-C01/SC-I15B-01 is the relevant unresolved D4 tension. I found no additional D1/D2 tension bearing on these repairs in those searched records. This was a targeted local search; external issue trackers and exhaustive historical predecessor records were not searched.
- **Persistence:** This final message is the review record, as requested. Repository persistence remains for the authorized integrator; no review file was created.

