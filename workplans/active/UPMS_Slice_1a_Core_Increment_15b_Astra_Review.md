# UPMS Slice 1a-core Increment 15b Review (Astra)

## 1. Reviewer, scope and decision

**Reviewer:** Codex, GPT-6, OpenAI family, serving the requested Astra review role. A more specific model identifier is not exposed in this session.  
**Harness:** Codex API agent; read-only filesystem, source, Git and document inspection.  
**Date:** 24 November 2026.  
**Governing protocol:** SSDP 7.2.1.

**Decision: NO-PASS for increment 15b within its stated scope.** Four concrete custody counterexamples are detailed below. The decision does not depend on the unfinished test runs failing.

This is **supplemental same-family review**, not the outside-family review required for Sol’s implementation. No files were written, created, renamed or deleted. No tests, mutants, product programs or PostgreSQL commands were run.

The reviewed worktree is at `613b7939ee1586a71169ce4071cc500b6c313bcf`. The implementation subject is `6a8e975..83fef98`; the subsequent changes through `613b793` are confined to tests and their records. The inspected tracked `src/` and `tests/` files match that tip.

D-183 approves the workplan; D-184 requires the replica contract on the test-host fixture. Neither accepts an implementation. Workplan §4.1 permits branch review here, not closure of entire evidence cases. The archive-mode pilot and the increment-16 restore boundary remain unchanged.

## 2. Files and hashes checked

**All 51 supplied hashes match**, including a final recheck. Hash identity establishes the reviewed inputs, not their correctness.

Prefixes below are literal repository-relative paths:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt15b/src/upms/`
- `T/` = `.dev/wt15b/tests/`
- `R/` = `.dev/runs/`

### Supplied package

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `W/UPMS_Slice_1a_Core_Increment_15a_Repairs_Claude_Review.md` | `1d3bcea988bd2237d76dfbbf98236cd52e39fb3d69fef7c25019233c9fa8beef` |
| `W/UPMS_Slice_1a_Core_Increment_15a_Repairs_Astra_Review.md` | `9d4f31becf4d24aa045a6a3049904b1ef54c061d520637f1ac85eba7897e5152` |
| `R/s15b/brief.md` | `5faa3243ad6a2a608c117cd947b23043e0090eb1b2a4f25ac33ca1193f213267` |
| `R/s15b/report.md` | `ef7d0a3ede483b2f9b3e41d0739bd79c33c1eb8a61483a53ff6110a4db937442` |
| `R/s15bf1/brief.md` | `2e61069b0dea30c5d1f4a6083e969b00819187d317b23d995ada2fe2ed9d7e9b` |
| `R/s15bf1/report.md` | `e874c4b2a16c939d4bbbb64f2ac4dd02437e956e82bb0506b50a613f6560f5d6` |
| `S/README.md` | `893e7fa4ccfab3c54a9db5c527a0c63f5b0707cfea9e20edd0c88bc0797b1d3d` |
| `S/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `S/archive_ops.py` | `d443745ee6f150f362d50cc8f116256701d26610116276137743c57254889f89` |
| `S/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `S/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `S/daemon.py` | `25c4dafe98f4c8a0f296b8be80e4249272818202c1b091cf753e35add38498c1` |
| `S/deletion.py` | `16564defbd2dc58b2a873fd499931df49906d538637cba7eb7fd95dfde80ac77` |
| `S/delivery.py` | `17b133892c3dc7f049989e509621275500b60fd29702ae72bb32eff210f36df8` |
| `S/disable_marker.py` | `9101c4456f18bb72a20f8f855077cadbe460eb1811480f9cf26a71d77d879998` |
| `S/keys.py` | `e2488b627dade1e7b6d2511681ac0d328592e6d5f810c873ee3e45b34f0e4f70` |
| `S/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `S/mirror.py` | `9b71c424b341a93c5908db1c6ddcc994610fb5b23af507e935245eb27fd07626` |
| `S/objectstore.py` | `34d60f9fbe5f34154069c7b7cedba9d33ec9b4e4f6841066693152b3f9fda30d` |
| `S/overview.py` | `fe818bea628d4b2022507f4baa25f409467419286e161b5de1dd4531831adce1` |
| `S/purge.py` | `0b369a30a9659ae70218ca4ae32796eb3f8f71ca517d993ca6f157494a760287` |
| `S/replica.py` | `88caf788105b38c58203a5aacadfe2935ffc94b3cd0f7c23e3a445630ac01b70` |
| `S/replica_backup.py` | `cc650f49e6f25b066e07c500c7de890fdb8194e268bdd63bb041db21f9ca3df1` |
| `S/restore.py` | `26d288a9143696467bd4731d272c3cbd05dd3cd8b061d9e036f32715521943ba` |
| `T/README.md` | `134c3fc5831faf2f0a51235c9fd237d88d4a26f808df35627d1937004f7529f2` |
| `T/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |
| `T/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `T/review_mutants.py` | `22122e3a313e0dbe3ff8239cabbd69f3283491cd6723e2498f92e76151f0b330` |
| `T/test_overview.py` | `406b5226aad16997cc6afbd6173e57ba5da872463f98d1a8037c8f27b54c8977` |
| `T/test_replica.py` | `7f27df5b94102f294306c527ec1233775e9b201d5ccda9da7c5bc3dec8bf1016` |
| `T/review_mutants_result_increment_10a_repair3.md` | `81df8e3664e5cb788cde4b42240bab3563054abffee43c9ab67f4b4fac5272cd` |
| `T/review_mutants_result_increment_10a_repair3_survivor.md` | `a0875ed48123e7d4fa3ec50715195c31501c877bbf18cc80b3cf0dc72ae1e122` |
| `T/review_mutants_result_increments_12_to_14a.md` | `7c0981eaaf5540596356fceeb2746fffd0c3f50254429166551f685de5a58730` |
| `T/review_mutants_result_increments_12_to_14a_rerun.md` | `f722856f4fbbcf9c0d1cf87aba4d8f5e9c5927b6c47cb65715e2b1854d324158` |
| `T/review_mutants_result_increments_12_to_14a_unix.md` | `a9c53552b66eed9bf0011bdbf21108873fd2a7070528b26059cd1c7fc6c53f77` |
| `T/review_mutants_result_increments_12_to_14a_unix2.md` | `f31b9bca19f128917794d088741f7d914340d1ae15937f7238bfea47c3b64f2b` |
| `T/test_deletion.py` | `68a0c629b8bc8eeb1b48343cfc63d8b2c4ba5d0f0afa972a769989dc0d742029` |
| `T/test_index_e2.py` | `1c3ebd7f93275dac2c1f04286d8308c0a58264c6119a80e7f931c92fbd369e8e` |
| `T/test_lifecycle.py` | `143d91a778aa30cd6464af6373b81ceb73d6df436956b4f51230d89eb91ac214` |
| `T/test_session_capture.py` | `214ac950cc17252e9d09fe7be092f1405af7c01550ddd35d5e06a7df6676309f` |
| `S/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `S/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `S/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |

### Additional authority and context bindings

| File | SHA-256 |
|---|---|
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `S/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` |
| `.dev/logs/wt15b_mod1.log` | `fcd5bfeee58b49a78978aff3cc9b4541259bda5d329d7083f3e138853a49d275` |
| `.dev/logs/wt15b_suite1.log` — incomplete snapshot | `8ce717546448fa825b641ce1ef21c824adbd813c4e2ace2b27b445b93fec78f7` |
| `.dev/logs/wt15b_unix2.log` — incomplete snapshot | `3cd6556815e67877503ba897922caf6a4a5c477c8b765a3ca1441e01dbc7353f` |

Context documents and unchanged modules were read selectively at relevant contracts and call sites, not exhaustively re-reviewed.

## 3. SERIOUS CHALLENGE: SC-I15B-01

**Disposition: sustained as a real D4 contract tension, extending SC-I14AR-C01. It is not a freely delegated implementation choice.**

**Owners:** D4 §5.2’s key-inventory constraint, §12.6’s completion semantics, §14.3’s physical backups and rotation, and §15’s destruction rule; evidence T84/V-16. Core §§12.4 and 12.7 constrain any resolution.

**Counterexample:**

1. Backup B₀ holds unit U’s wrapped key.
2. U is purged; its key becomes `destroy_pending`.
3. Before B₀ rotates, B₁ copies the still-pending wrapped key.
4. B₀ rotates, but B₁ holds destruction back.
5. Daily B₂, B₃, … repeat this process indefinitely.

Every individual backup can rotate within seven days while destruction and deletion completion never occur. The key snapshot explicitly selects all inventory rows whose state is not `destroyed` (`replica_backup.py:234–243`).

This exposes the same distinction as Owner Questions 11 §9: holding a backup of **what the key protected** versus holding another **copy of the wrapped key itself**. The fixed-copy T84 test does not decide between those contracts.

Retaining known holding copies is the correct conservative implementation response. It does not resolve the liveness conflict. The D4 owner must decide the destruction predicate and how physical backups cease perpetuating the relevant bytes. An archive-only exclusion rule is insufficient without addressing physical pages and WAL.

**Limit treatment:** the inability to establish completion during continuous backup production can remain an explicitly open development limit. That does not amend accepted authority or establish the promised completion behavior. I do not close SC-I15B-01 or SC-I14AR-C01.

The product explicitly reports `erasure_claimed: false`. Nevertheless, the separate inventory defects below prevent a blanket conclusion that no completion claim is made while a copy may exist.

## 4. Findings

All counterexamples below are **static traces, not executed reproductions**.

### F-15B-A01 — High: publication temporaries survive a successful mirror purge

**Locations:** [objectstore.py:299](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/objectstore.py:299), `expire_staged` at line 254, `remove_staged` at line 384 and `remove` at line 395; [mirror.py:68](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/mirror.py:68), `current` at line 75; `purge.py:254–280`.

**Contract:** D4 §§12.6–12.7; PURGE-M; disabled-copy exit by verified purge.

**Counterexample:**

1. Capture commits, then mirror publication writes and fsyncs `.tmp.<U>.<random>` inside U’s object shard.
2. The process crashes before the publication `finally` removes that file.
3. Restart republishes U from its durable stage. The orphan temporary is younger than one hour, so `expire_staged` preserves it.
4. Delete U before that hour expires.
5. `mirror.purge` removes staging names and U’s committed name. Neither operation removes the shard temporary.
6. Purge records mirror completion and can advance to `purged_live` while the temporary still contains U’s ciphertext.

`mirror.current` and `purge.resynchronized` likewise inspect committed names and ordinary staging names, so they can treat the mirror as clean or record a verified custody exit despite the orphan.

**Bounded repair:** make the object-store purge primitive remove and durably verify absence of publication temporaries belonging to the exact unit, under the existing publication/purge exclusion. Make mirror cleanliness and resynchronization use that complete surface check. Add a crash-residue test before expiry and a mutant omitting temporary cleanup.

This also exposes an **inherited primary-store analogue**: the shared `ObjectStore.remove` has the same omission. The new mirror branch must not inherit it as acceptable behavior.

### F-15B-A02 — High: disabled-copy accounting assumes PostgreSQL stops receiving new units

**Locations:** [replica.py:92](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica.py:92); [deletion.py:613](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/deletion.py:613), especially lines 620–621; [keys.py:444](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/keys.py:444).

**Contract:** D4 §12.6, §14.5’s disabled custody, §15’s copy inventory; BK-5 and L-6.

`Core.disable` detaches KMS synchronization and clears runtime flags. Subsequent transactions use `synchronous_commit = local`. It does not stop the standby’s WAL receiver. PostgreSQL’s `local` setting removes the replication wait; it does not disable replication. [PostgreSQL 16 documentation](https://www.postgresql.org/docs/16/runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT).

**Counterexample:**

1. Enable the replica, then disable it while the standby remains connected.
2. Create U after the disable, using an existing scope key. Give U protected canonical content, such as a declaration.
3. Allow ordinary asynchronous replay to deliver U’s canonical fields and wrapped key to the standby.
4. Stop the standby before deleting U.
5. Delete and purge U on the primary while replication remains disabled.
6. `secondary_copies` returns no copies because U’s creation position is greater than the last disable position. `inventory_copies` makes the same exclusion.
7. With no other backups, deletion can reach `complete`, although the stopped standby retains recoverable content.

The current BK-5 tests create their target **before** disable and therefore cannot distinguish this behavior.

**Bounded repair:** stop using the disable position as proof that later units never reached the standby. Conservatively retain possible standby custody until verified resynchronization or a correctly scoped owner attestation. If the implementation instead establishes a real replication cutoff, bind the inventory exclusion to that verified cutoff. Add the connected-disable → post-disable creation → standby loss trajectory.

### F-15B-A03 — High: primary WAL spool copies are absent from deletion and key custody

**Locations:** [replica_backup.py:96](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:96), `tick` at lines 119–122, `_send_wal` at lines 265–299; `tests/pgcluster.py:82–88`; `deletion.py:635–687`; `keys.py:529–541`.

**Contract:** D4 §§5.2, 12.6, 14.3 and 15.

`spool` durably copies a completed WAL segment without recording custody. Its inventory row appears only later, when `_send_wal` runs. `tick` returns immediately while the replica is disabled.

**Counterexample, independent of F-15B-A02:**

1. Disable replication and keep the standby unavailable.
2. Create U after disable, with protected canonical fields and its wrapped data key.
3. PostgreSQL’s still-configured archive command copies the containing completed WAL segment into the primary spool.
4. Delete U while disabled.
5. No secondary-copy hold applies to this post-disable unit, and no WAL inventory row exists because shipment never processed the segment.
6. Key destruction and deletion completion proceed, while the explicit spool copy remains. Disabled ticks neither inventory nor rotate it.

This is a managed file copied by the backup mechanism, not merely inaccessible filesystem residue. I-164 acknowledges possible spool growth but does not make those copies discoverable to deletion.

**Bounded repair:** include primary spool custody from durable creation or through a conservative reconciliation boundary that precedes completion. Preserve local and secondary custody separately until each has a verified exit. Reconcile and clean local backup artifacts while disabled without requiring secondary reachability. Test completion with an unshipped segment containing the deleted unit.

### F-15B-A04 — High: a physical base’s logical cut is used as its complete byte-containment interval

**Locations:** [replica_backup.py:207](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:207), lines 234–243 and [325–331](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/replica_backup.py:325); `deletion.py:637–654`; `keys.py:453–458`.

**Contract:** D4 §15’s recoverable-copy inventory and §12.6’s truthful completion; SC-I15B-01’s claimed conservative accounting.

`_finish` assigns every base, payload snapshot and key snapshot the interval `[cut, cut+1)`. Copy accounting subsequently excludes that base for a key destroyed before `cut`.

A physical base is not a logical dump. PostgreSQL updates and deletes can leave old tuple versions, and `pg_basebackup` copies cluster files. [MVCC/vacuum documentation](https://www.postgresql.org/docs/16/routine-vacuuming.html#VACUUM-FOR-SPACE-RECOVERY), [pg_basebackup documentation](https://www.postgresql.org/docs/16/app-pgbasebackup.html).

**Counterexample:**

1. Purge U before physical backups are enabled, with no holding archive. Its protected canonical rows are deleted and its wrapped-key column is cleared.
2. Before the old tuple versions have been removed, enable physical backups and take a base at later cut C.
3. The physical base contains the old protected fields and wrapped-key bytes. The scope still exists, and the companion key snapshot exports its scope key.
4. At publication, the base receives `[C, C+1)`.
5. Because C follows U’s destruction position, U’s deletion and key inventories exclude this base.

The base can therefore contain recoverable historical bytes that its inventory says it cannot hold. This requires neither operator rollback nor resurrection through the serving API.

**Bounded repair:** distinguish the recoverable database cut from conservative physical-copy containment. Do not exclude historical key/content copies solely from the logical destruction position. Keep uncertain physical custody visible until exclusion is established; route the semantic removal/destruction solution through SC-I15B-01. Add a byte-level test of a decrypted physical base taken after logical purge/destruction, using identifiable protected fields and wrapped-key bytes.

The explicit refusal to claim cryptographic erasure remains correct, but it does not justify omitting an identifiable backup copy.

## 5. Readings and follow-ups

### New readings

| Reading | Disposition |
|---|---|
| **I-161 — mirror acknowledgement and recovery** | Supported for the ordinary capture/publication and missing-primary recovery paths. No acknowledgement-before-durable-mirror defect was established. Publication residue needs F-15B-A01’s repair before complete cleanup claims hold. |
| **I-162 — protection and resynchronization** | The live-payload, standby-head, authenticated-log and KMS checks are present and wired into status, L0 and archive construction. The claim that old mirrored copies clear before protection returns is incomplete: shard publication temporaries are omitted. |
| **I-163 — deletion and disabled custody** | **Not sustained as written.** The two-transaction standby purge confirmation is sound in the ordinary path, but verified mirror cleanup is incomplete, and “units present by the disable revision” excludes possible later standby copies. F-15B-A01/A02 apply. |
| **I-164 — physical recovery cuts** | Encryption, staged secondary custody, daily scheduling and seven-day rotation mechanisms are present. The custody account is incomplete under F-15B-A03/A04. Matching inventory labels do not establish a recoverable physical cut. The stated restore, timing and disk limits remain open. |
| **I-165 — continuity decision** | Supported at the stated library boundary. A newer verified marker defeats affirmative attestation; unknown/declined continuity remains unproven. Durable attestation, owner-direct entry and assembled restore stay at increment 16. |

### 15a round-two follow-ups

| Item | Disposition |
|---|---|
| **N-1** | Recorded in I-158 as a late-visibility limit. This is documentation of the risk, not a fix or a measured one-second bound under lock contention. |
| **N-2** | Corrected: complete local log is distinguished from reconciliation with an unreachable copy. |
| **F-15AR2-A01** | Corrected: operator rollback and accidental frame-boundary media loss are separated. The owner’s fault-envelope question remains open. |
| **N-3** | Implemented: `Connection.handle` maps `PositionConflict` to `recovery_log_unavailable{reason: log_conflict}`; `Core.status` reports `log_conflict`; manual recovery is listed as owed. |
| **`configuration_pending` mutant** | Present as `c15b_ack_old_mode`, with a directly targeted admission test. Execution remains conditional. |
| **L-6** | Implemented for the tested pre-disable population, but **not closed** because of F-15B-A02. |

## 6. Budget fix, tests, mutants and regression

### `83fef98`

**The repaired assertion was a test defect.** D4 §10.10 permits content equal to the remaining allowance. Nothing guarantees a positive remainder after an arbitrary 862-token allowance.

The replacement test:

- derives headroom from the L0 cap;
- checks the protected task key;
- checks the recorded content charge against the response;
- verifies the remaining ledger balance;
- exhausts it and checks refusal without content or a send right.

The commit changes only that test. With no replica bound, `overview.py:385–388` retains the existing warning provider, and the warning enters the ordinary `pack` path. I found no evidence that the fix conceals a product accounting change.

**Unresolved:** why that particular rendering consumed exactly 862 tokens. The failure log contains the assertion and no rendered page. Exact-fit legality settles the invalid assertion; it does not reconstruct the missing rendering.

### Evidence strength

The mirror tests exercise staging failure before canonical capture, recovery from the mirror, missing-both-copy reporting, ordinary mirror deletion and delayed standby replay. BK-5 exercises resynchronization and attestation for units created before disable. The node-loss test decrypts a payload using surviving secondary state.

Those are useful branches, but they omit the four trajectories above.

The physical-backup test has narrower coverage than full V-16:

- It supplies closed WAL segments deterministically; `SHOW archive_timeout = 1min` does not measure a maximum delivery gap.
- It verifies matching inventory positions and decrypts payload/key snapshots.
- It does not restore or independently validate the base against the claimed cut.
- Its T84 completion phase rotates a fixed holding set before resuming later backup production.

Consequently, a defect replacing `base.age` with encrypted non-backup bytes while preserving metadata and the payload/key parts would escape the current base-content assertions. This is an evidence limitation, not an executed mutant result. Physical restore remains explicitly deferred to increment 16.

### Mutants

A read-only AST/literal inspection and in-memory anchor check independently found:

- **678 definitions**
- **24 `c15b_` definitions**
- **0 invalid anchors**

No mutation was written or run. Anchor validity does not establish a kill. Several mutants exercise helpers directly; they cannot substitute for missing caller, crash-residue or custody trajectories.

The carried-forward changes are test-only. The stronger paging assertions remain present, and the lifecycle skip probe checks the product’s bound peer-handle capability rather than Python’s unrelated `pidfd_open` availability. I found no conflict with the 15b product changes.

### Run records

The inspected TCP failure log records **390 tests, one failure, 26 skipped**. The failure is the repaired budget assertion.

The inspected full-suite and second Unix-run snapshots have **no terminal result**. I therefore do not count either as passed. The reported 343-test Unix result, 43-test overview rerun and nine offline mutant kills were not reproduced.

### Shared-module regression assessment

The no-replica paths generally retain their earlier dispatch: mirror operations become no-ops, overview retains the archive protection provider, and the physical-backup thread requires an explicit binding. I found no additional accounting or ordinary capture regression in those paths.

That is a bounded source assessment, not a regression pass. F-15B-A01’s primary-store analogue remains relevant to the archive pilot. Disabled-but-bound operation also needs the new F-15B-A02/A03 trajectories; it cannot be equated with a never-bound pilot.

## 7. Decision and required closure

**NO-PASS for increment 15b within its stated scope.**

The decisive failures are:

1. mirror publication temporaries survive a claimed live purge;
2. post-disable standby copies can disappear from custody accounting;
3. primary WAL spool copies can remain unlisted through deletion completion;
4. later physical bases can contain historical bytes excluded by their logical cut interval.

F-15B-A01 and F-15B-A02 independently suffice for NO-PASS. Passing the existing suite and all current mutants would not eliminate these counterexamples.

A replacement candidate needs bounded repairs and discriminating tests for these paths, followed by the required affected regression and intended-test mutant results. SC-I15B-01 requires an explicit owner disposition; conservative noncompletion may remain an open limit, but false completeness or omitted custody may not.

No evidence case, implementation acceptance, deployment, physical-secondary qualification, P-2, P-3 or P-10 is closed by this review.

## 8. Review disclosures

**Material findings.** Four High implementation findings and the sustained SC-I15B-01 contract tension. No new scientific-formulation or numerical-method defect was established. No subagents were used.

**Realized results and null envelope.** I produced source-inspection conclusions, package-hash checks and an anchor-applicability result. I reviewed selected existing test-log results and implementation reports; I did not reproduce their executions. This is review evidence, not runtime qualification.

Examined: the implementation delta, test-only overlay, relevant shared call paths, authority and ratification records, mirror/custody/backup logic, 15a follow-ups, new test design and mutant definitions.

Materially unexamined: actual counterexample executions; complete crash schedules; physical restoration to the recorded cut; production OpenBao; off-machine transport; provider behavior; wall-clock WAL delivery; resource-envelope performance; final suite and mutant outcomes. Materiality was judged against truthful durability, deletion, custody and accounting claims.

**Variants.** I compared the baseline and the `4cb0fd8`, `83fef98` and `613b793` source states statically. I checked 678 mutation edit sequences for anchor applicability in memory and examined the 24 new mutants’ intended claims. I executed no product variants, performed no empirical selection and used no held-out data. The author’s reported five implementation snapshots and nine offline mutant executions are separate lineage; this review does not reconstruct the complete development search history.

**D1/D2 tension search.** I inspected the accepted D1 1.22 and D2 1.11 bindings, their ratifications and review records, the core-6.25 closure ledger, semantic history, and targeted local workplan matches for the current and predecessor authority identities, context accounting, deletion, F-D122-01, F625-01, SC-P6-01 and the recurring-copy challenges.

Relevant recorded entries:

- **F-D122-01:** Codex/Astra’s D1 predecessor-label finding; recorded as nonblocking editorial debt and carried by later ratification/Gate-0 records. It does not alter this review’s deletion contracts.
- **F625-01:** Codex/Astra’s D2 grouped-unit-cell defect; D-135 treats it as editorial debt. The defining quantities govern; no model-token conversion was used here.
- **SC-D2110-01 and related content/envelope tensions:** the closure ledger records their resolution through separate quantities and content-only allowances.
- **SC-P6-01:** raised by Claude and sustained by Codex; design disposition is owner-decided through the mode split. Operational closure remains owed at Gate 1a-core under D-181/D-182.
- **SC-I14AR-C01 / SC-I15B-01:** the local records preserve the unresolved D4 destruction/completion tension. Owner Questions 11 is a question record, not a decision.

Native remote issues, private records and original owner conversations were not accessed. The search is therefore local and bounded; it is not a claim that no other tension exists.

**Persistence:** this final message is the authorized review record. No repository artifact was created. The integrator can preserve it as a new review record; it does not authorize editing frozen inputs.

