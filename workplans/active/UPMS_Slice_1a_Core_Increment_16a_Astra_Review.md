# UPMS Slice 1a-core Increment 16a Review (Astra)

## 1. Reviewer and boundary

**Reviewer:** OpenAI family, GPT-6-based Codex reviewer. “Astra” identifies the requested review slot; the exact backend model variant is not independently exposed to this review.  
**Harness:** Codex, read-only shell inspection and in-memory hashing.  
**Date:** 24 November 2026, America/Chicago.  
**Method:** SSDP 7.2.1, bound by workplan candidate 4; software-implementation and software-design review skills applied.

**This is additional same-family review of Sol’s implementation, not the required outside-family review.** The supplied briefs, reports and prior reviews also create anchoring limits.

Subject:

- Baseline: `621b50882c59c8aa400dd7463dd7cbf29f8611dc`
- Candidate: `cfe98733cd5809c8bc9267000ef9264143bb7049`
- Worktree: `.dev/wt16`
- Reviewed change: `621b508..cfe9873`

No files were written, created, renamed or deleted. No tests, migrations, services or write-producing product programs were run. This response is the review record.

## 2. Files and hashes checked

All **57 supplied hashes matched at entry and completion**. The subject worktree had no tracked differences from the pinned candidate.

Paths below are repository-relative.

### Supplied authority and reports

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
5c194b6d8bc8b80896e9525c87b36b0bcf5c497af08a81d0863c633335a2ed99  workplans/active/UPMS_Owner_Questions_12_2026-11-24.md
2c554bc7a2c6c31a22502572cc3df14f13e62c0bf57cf8fbe7f4cbd786985791  .dev/runs/s16a/brief.md
e6be4d0991a1e14d85d0fd2aad35cb423b931f1001432e6e2284a3de19aa1a2b  .dev/runs/s16a/report.md
4e4e5eb7557b2602390124a84b86bac07dc8d3b77af84bc812057eaeacc0017d  .dev/runs/s16af1/brief.md
b130da8b7e2af138f9b09574e1fed06209de619667684524ed966eec724f08f4  .dev/runs/s16af1/report.md
10c1ac020c8ab7bdb8e1d38329092527d3971a789369867923b40195c37abe77  .dev/runs/s16af2/brief.md
67936703ea4a255320d5c39e2fd07456deb9fac6017660336c9a69422fe44b44  .dev/runs/s16af2/report.md
3805252528bc1c6b39327df1c9f0bac0cbc4ed8dca7f6d46a1e5d17577959bf5  .dev/runs/s16af3/brief.md
d3e9b567a686bf569cbfbd634c8eb9dfaafa9ee421b7bd4f22d511781071fc03  .dev/runs/s16af3/report.md
9306d17874ffe5fe068e181bfb0b7005456e64cf3020d423a1a54be45d7826d1  .dev/runs/s16af4/brief.md
cee7557e7e91435c86f9c739997efd2cfcfe098ad558b3a0e33b6777a9dc6f3a  .dev/runs/s16af4/report.md
88d4563d582436814388e626df2e89c70bf57d19d82dc4eeed44d5026a0681fe  .dev/runs/s16af5/brief.md
c232d94e8247acc505afd02fa07048a6bccc83e4f3aba549adaf28e41b05e636  .dev/runs/s16af5/report.md
```

### Supplied implementation and tests

```text
f4ba58ba076ec6e9fd80b599f317b6e8b97730fc8e676f2276077e42c98ccf13  .dev/wt16/src/upms/README.md
dee2b9c5271f7b5ea4f473aa5722e476a8bff99754bf638cd00c084f40a77979  .dev/wt16/src/upms/archive.py
ffbcbe064028d398ff6fba78c85d09f01efaa255efa2c155f14ceae363bbbd86  .dev/wt16/src/upms/archive_ops.py
d336a1654d4ca8e6e1310fa3f2c6bdfd291eb5df3da6998801807d18910c3bf9  .dev/wt16/src/upms/backup.py
bb7944248cb7d5ab842bf901534e108fb65f0ee53d1cf486425281bdc44c446d  .dev/wt16/src/upms/backup_worker.py
b224b7e6df58c6b73e0c1c9c4426bbd7c43580cba54eeab00d20857984249c05  .dev/wt16/src/upms/cli.py
97d7b038772d2b196e43e97641356b53aa971d3824d2e2b15b2356b042a7a5f8  .dev/wt16/src/upms/daemon.py
0d20db9ffd24f2911c5a153c579b20b47f5cb6140a6cc56c80a5d6fef6a372e5  .dev/wt16/src/upms/db/migrate.py
2cf271d285c025bf73e06ca53651e150a5d79bd8292cc43908008a3a446ec86f  .dev/wt16/src/upms/db/migrations/0019_restore_assembly.sql
90ad49fca7beb996ed4f883aa8c6540f40c35675f9e8109ed7edb8f7e7394538  .dev/wt16/src/upms/deletion.py
8bbf6d2425d75c631638a4f44643680dd35e8c3164718f289790791493dfecac  .dev/wt16/src/upms/delivery.py
f93a4761f77427e733a30bb819bda9648870ddffe0b38c3dfc4515c80b9fa55f  .dev/wt16/src/upms/errors.py
d1753853f83fd10e647ab6deba4aac200b1471cd1b7b8108244fd231d261ad28  .dev/wt16/src/upms/history.py
d0af4d0c53713a31ce3d3288204d4256b3188a0e5282a2c6fa334c4621b2bd05  .dev/wt16/src/upms/keys.py
70f4feef297b2a40c2d267e38160b3e5fb86f709a49dcbeb25817381e8d7264f  .dev/wt16/src/upms/logged.py
63460590851ad3d7e41f4b0d49d8ab9c8c1bc35318ed641aefe90303c3f6ea00  .dev/wt16/src/upms/overview.py
a2bc57a61ad82a50ceda5ae549ab3853fff85c636ffd5e02b5298656ee929536  .dev/wt16/src/upms/physical_restore.py
4c7001e43b5bbd0adea95040618cffb7e5caf450277bb860ce26411e0afafd14  .dev/wt16/src/upms/reads.py
705fd3ee3fe07bad33808e62d374f7e569f4ed4b67fa1065f8d00e7f0a6994ea  .dev/wt16/src/upms/reconcile.py
04f9485696dc55ea7e08d1edc5da80c0339d230a48042532a440af10b22ae259  .dev/wt16/src/upms/recovery_log.py
f64c5b93399e93cf88e3704106d3795da1b7b65d3abf22ac065762803fe0ff46  .dev/wt16/src/upms/replica.py
392a41ccd0148f259836582f960bee5cc803e5606d7772008bcea309a8a26507  .dev/wt16/src/upms/replica_backup.py
2a249fa57f3f9af62189a3aeeb4c2a5ab769cf1cbbab11e028e6549267bb6ade  .dev/wt16/src/upms/restore.py
37b8c672dd4e8ad9de27abc5e42a57e5b2acd18171e367a9483736fce556dd6f  .dev/wt16/src/upms/restore_command.py
33882eedc05bd21bc14b10d71f96c90ea94c036f2ba6526aa82367b64f56c1aa  .dev/wt16/src/upms/restore_coverage.py
53937a8101d6bdaf693b1c7eab3eb5ae408b0a64f5e90997e1c0ea25f9dd19b8  .dev/wt16/src/upms/scope_controls.py
007e2531c8dde664c992db24a431f334421703b0fae4993c3b160ca39a48fcc8  .dev/wt16/tests/README.md
a10b953a806e8c58f3d064e10b7aac6328bf20f805e37b1601af5a0bf65ffdea  .dev/wt16/tests/review_mutants.py
679e00cf77683ec4dfd029aebbf873ca081f60b1f8fbaf2756732fb78c4d9216  .dev/wt16/tests/test_daemon.py
2b440a414e8c8d199f60e15aac5100c29cf067fa85edf1175b7ea0fa38bcdace  .dev/wt16/tests/test_migrate.py
07b51d8f314e168188b719b83635e1968cf8c24a289ab1ed9c0417515583b02d  .dev/wt16/tests/test_replica.py
8f680acabee17b2a6111fb56710192d1dbf7a26c6ada2d9aa2e848fca94c3f50  .dev/wt16/tests/test_restore_assembly.py
e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f  .dev/wt16/src/upms/committer.py
800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0  .dev/wt16/src/upms/capture.py
7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512  .dev/wt16/src/upms/sessions.py
b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c  .dev/wt16/src/upms/crypto.py
57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a  .dev/wt16/tests/base.py
2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e  .dev/wt16/tests/pgcluster.py
```

### Additional authority and context bound during review

```text
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28  workplans/active/UPMS_D1_1_22_Astra_Review.md
9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f  workplans/active/UPMS_Candidate_6_25_Independent_Review.md
f536b1a9d51bccdc793b2c54b62e7e76efb8e74c88664cc87aa793a1504d72f4  workplans/active/UPMS_Core_6_29_Astra_Review.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5  .dev/wt16/src/upms/lifecycle.py
7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7  .dev/wt16/src/upms/credentials.py
4afdea79a588a763d3955aea0833eee9f120251ae109c32d8f074c616e182706  .dev/wt16/src/upms/config.py
ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29  .dev/wt16/tests/__main__.py
```

### Existing run-log snapshots inspected

These hashes bind the bytes observed, not independently verified execution provenance.

```text
becfd7ee97fe56676cce3378be77ccf75146eea4f5a334b72d8709e9499a1b79  .dev/logs/wt16_unix1.log
330b869e51634871013d97107482f4ed4ede2e8809fd103e069c98a193b7ba2e  .dev/logs/wt16_unix2.log
974cbd2df4775ac575c4aa8a0076f2feb60ef3d5481efe2644101e4594a22305  .dev/logs/wt16_unix3.log
3a2294a0d31aa2ad6885f08b5ed172d6ae244ebed2b565c3046718f4d3140649  .dev/logs/wt16_unix4.log
df006d257506ada643fd6cd088e9a4d9aa68376a80b3aec217e88696cd708b6a  .dev/logs/wt16_unix5.log
4bc7da4b0a5fe9b24b2d4eaf9213bf033f4d6dc7b8368f7e147ac40be8e8c7c5  .dev/logs/wt16_unix6.log
3b181338f0c0a86c7747b9cae43a52cae3712582cf0b5f97d3df8d24c2279f2d  .dev/logs/m16a_s1.log
35fae3b3d75b5ab4a7e5f8b2cbe5932799f5d4a30f5385bda15db37be64c9fee  .dev/logs/m16a_s2.log
35fae3b3d75b5ab4a7e5f8b2cbe5932799f5d4a30f5385bda15db37be64c9fee  .dev/logs/m16a_s3.log
35fae3b3d75b5ab4a7e5f8b2cbe5932799f5d4a30f5385bda15db37be64c9fee  .dev/logs/m16a_s4.log
35fae3b3d75b5ab4a7e5f8b2cbe5932799f5d4a30f5385bda15db37be64c9fee  .dev/logs/m16a_s5.log
35fae3b3d75b5ab4a7e5f8b2cbe5932799f5d4a30f5385bda15db37be64c9fee  .dev/logs/m16a_s6.log
```

## 3. SERIOUS CHALLENGE

### SC-I16A-01 — Sustained: accepted redaction-recovery obligations need reconciliation

**Earliest owner:** D3 core 6.29 §12.5 and T04, with D4 §§14.1/14.4 and evidence 1.53 T04, X12 and BK-1.

The conflict is concrete:

1. Archive A contains original revision O.
2. Redaction subsequently commits replacement R, retaining some bytes of O. Its operation and decision survive in the recovery log.
3. All newer canonical/payload copies of R are lost.
4. A is restored with a proven latest log.
5. The implementation reinstates O’s deletion barrier, lists R as missing, and purges O’s restored payload.

The inspected replay owner, [lifecycle.py:306](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/lifecycle.py:306), recreates the control and deletion barrier; it does not reconstruct R. Thus the retained bytes also become unavailable, although A initially contained them inside O.

Core T04 requires retained spans to survive through the replacement. X12 explicitly requires the replacement and barrier to be re-established when their canonical rows are absent. BK-1, however, explicitly expects missing post-cut replacement payloads to be reported. Merely reporting R missing cannot establish all three obligations.

**Disposition:** This is a material ambiguity/conflict in accepted D3/D4/evidence authority, not an implementation choice that Sol can settle. It is also not established as fundamentally impossible: the original bytes and logged offsets may permit deterministic reconstruction. That possibility does not settle the required identity, metadata, provenance, key and processing-state semantics.

The owner must reconcile the guarantee through a reviewed successor or an explicit authoritative scope decision. D-147 does not authorize silently weakening ratified preservation guarantees. The current implementation can be described as a bounded barrier-and-missing-reference implementation, but that description does not close the challenge.

**Removed-content safety:** The inspected pre-redaction-cut replay path establishes the redaction barrier and purges the original payload before opening. I found no counterexample here that serves the removed bytes through that path. This is static evidence, not comprehensive runtime or serving-plane qualification.

The test using a cut that already contains R establishes a different branch and does not answer SC-I16A-01.

## 4. Findings

All counterexamples below are source-derived trajectories, not newly executed tests.

### F-I16A-A01 — High, blocking: archive restore discards the supplied off-site log binding

**Contract:** D4 §§14.1–14.2 and §14.4 step 2; BK-3’s durable continuity observation.

**Locations:**

- [restore_command.py:381](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore_command.py:381), `_stage_archive`: reads `args.replica_log` into bytes but does not retain its endpoint.
- [restore.py:151](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:151), archive restore-state insertion: omits `replica_log_socket`.
- [restore.py:445](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:445) and `restore_remote` at line 476: affirmation attempts to recover that missing binding.
- [restore.py:546](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:546): constructs the log writer with `remote=None`.

Only the physical loader writes `replica_log_socket`.

**Counterexample:**

1. Restore an archive whose effective backup configuration has replication enabled, supplying a reachable off-site log at head H.
2. With no obstructing marker, affirm continuity through the owner command.
3. The archive restore-state row has a null endpoint. `restore_remote` therefore returns `None`.
4. The continuity operation, its decision and the subsequent restore record are written through a local-only recovery log.
5. The command returns its successful result while the supplied off-site service still lacks those acknowledged entries. Loss of the restored local instance loses them.

D4 §14.2 requires every enabled copy to hold an operation’s decision before acknowledgment. The later degraded-serving gate does not repair the already acknowledged local-only log operations. This finding does **not** claim that ordinary protected captures are incorrectly admitted.

**Bounded repair:** Preserve the supplied endpoint in archive restore state and use it for restore-owned log operations while replication remains enabled, respecting any replayed owner disable. If the required copy becomes unavailable, retain a resumable pending/closed result. Add an assembled test that checks both actual log services after affirmation and interrupts off-site acknowledgment.

The existing BK-3 test checks the local observation and subsequently disables replication; it does not establish this dual-copy durability.

### F-I16A-A02 — High, blocking: a proven fresh archive restore can erase its data-loss interval

**Contract:** Core §12.4; D4 §14.4 step 4; D-123; D1 1.22 §6.3.

**Locations:**

- [restore_command.py:543](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore_command.py:543): a fresh destination receives `gap_end=None`.
- [restore.py:379](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:379): the temporary unproven interval and canonical gap are separate.
- [restore.py:462](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:462): successful continuity clears `unproven_interval`.
- [restore.py:599](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:599): records `interval or gap`, now null.

**Counterexample:**

1. Archive A is taken at t₀.
2. An ordinary capture E commits at t₁. Its payload is not in A or the content-free recovery log.
3. The machine and E’s newer data copies are lost, but a current off-site recovery log survives.
4. Restore A into a fresh destination and affirm continuity.
5. The restore becomes `proven`, while E remains absent. Both interval fields become null, so the restore record and `gap_lines` disclose no lost interval.

Proof of the recovery-log head establishes recovery of logged restrictions and decisions. It does not establish recovery of post-cut captures.

**Bounded repair:** Record the possible canonical-data-loss interval independently of the log-proof interval. Affirmation may clear uncertainty about logged controls, but must preserve any canonical recovery gap. Use evidence-supported endpoints; do not invent an exact loss boundary. Exercise fresh archive recovery with a post-cut unlogged capture and inspect status, history, targeted reads and overview.

The existing gap mutant is exercised on live replacement and physical-cut branches, which supply a gap endpoint. Those branches do not detect this omission.

### F-I16A-A03 — Medium, blocking: overview timeout fallback drops an already-known restore warning

**Contract:** D4 §14.4 step 4; D-123; D1 §6.3 and F-49.

**Locations:**

- [overview.py:370](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/overview.py:370): reads the restore lines.
- [overview.py:405](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/overview.py:405): timeout fallback calls `partial_page` without them.
- [overview.py:462](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/overview.py:462): `partial_page` calls `pack` without `restore_lines`, whose default is empty.

**Counterexample:** On a restored instance with a recorded gap, an overview reads that gap successfully, then reaches its scan deadline during assembly or packing. It returns a partial overview without the restore interval or restore identity. The generic stale/partial notice describes incomplete execution; it does not disclose the distinct loss of canonical records.

**Bounded repair:** Carry the known restore lines through `partial_page` and its budget fallback, accounting for their rendered size. If necessary qualifications cannot fit, withhold the content or use the established bounded refusal path. Add a deterministic deadline test after the gap has been read, including the empty-locator fallback.

### L-I16A-A04 — Medium liveness limit: `unknown` prevents a later affirmative answer for the unchanged candidate

**Locations:** [restore.py:455](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt16/src/upms/restore.py:455), request identity; `Continuity.apply` at lines 514–520; migration 19’s primary key.

**Counterexample:** The owner answers `unknown` for an eligible candidate, then obtains the needed information and answers `yes` without any head or marker change. Both calls use `continuity:{restore_id}:{candidate_digest}`, but their argument digests differ. Ordinary idempotency enforcement returns `idempotency_conflict`. The canonical observation also permits only one row for that restore/candidate pair.

**Disposition:** A conservative liveness limit, not evidence of unsafe opening and not an independent basis for this NO-PASS. A fresh restore remains a workaround; an archive restore may instead take the explicitly acknowledged unproven branch. Neither makes the second answer work on the existing candidate.

**Bounded repair:** Give distinct owner observations distinct request identities while preserving retries of each observation, and retain their answers without overwriting history. Alternatively, explicitly document the one-answer limitation for owner disposition. Merely adding the answer to the request identity is insufficient unless canonical observation storage is reconciled too.

## 5. New readings and evidence disposition

| Reading | Disposition |
|---|---|
| **I-169 — Head and owner evidence** | Head comparison, marker obstruction, explicit `unknown`, reauthentication and log-based observation replay are supported by inspection. Durability is not established for archive restoration because of F-I16A-A01. L-I16A-A04 bounds repeat answers. |
| **I-170 — Cutover and credentials** | The inspected path reauthenticates, quiesces admission, publishes through the ordinary archive writer, stages replacement credentials and exchanges stopped directories. The stated temporary-target crash residue is a disclosed limit. Crash-complete assembled qualification remains unestablished. |
| **I-171 — Physical custody and recovery** | The reader checks cut metadata, WAL names, base verification, canonical position, key inventory and live payload decryption; the readiness repair waits for SQL-confirmed recovery completion. These support the bounded mechanism, not pilot-scale recovery or comprehensive fault qualification. |
| **I-172 — Restore decisions and retries** | Inspection supports outcome-sensitive replay, unresolved containment and historical deletion retries bound to the original argument digest. No additional concrete defect established in those inspected paths. Per-kind interruption coverage remains incomplete as the inventory states. |
| **I-173 — Scratch restore and serving** | Scratch credential placement and the common replay/purge path are supported. The coverage claim is rejected as complete because of F-I16A-A02 and A03. Built tier declarations do not qualify deferred retrieval behavior. |
| **I-174 — Custody boundary** | The inspected deletion/key paths apply the restore fence and conservatively retain holds when creation evidence is missing. Returning copies require full signature and archive-identity verification. No additional concrete defect established within this inspection; provider and continuous-copy limits remain. |

The branch inventory generally distinguishes realization from closure and explicitly preserves the pre-redaction-cut question. It must additionally record the counterexamples above. No case closes at 16a.

**Existing results inspected:** The six Unix logs end with, respectively, 748 tests failing, 327 tests failing, 23 tests failing, 87 tests failing, 28 tests with one failure, and **28 tests OK**. The second log specifically records **four failures and two errors**, rather than six assertion failures.

These logs support the reported repair trajectory. They do not establish a complete affected-suite pass at the final candidate. Their commit associations are supplied by the package; the short logs do not independently attest all execution inputs.

**Mutants:** At the final inspection, the six shard logs contained no completed intended-test kill records. Shard 1 reported selection only; shards 2–6 additionally said **`control passed, 0 tests`**. That wording does not establish that a whole-suite control executed. It might reflect reporting or runner behavior; this review did not determine which. The required 30 intended-test kills remain unverified.

Relevant evidence still needed includes:

- final-candidate affected regression and complete mutant records;
- dual-copy continuity durability;
- proven fresh-archive gap disclosure;
- overview fallback preservation of restore qualifications;
- assembled crash observations through cutover and credential renames.

## 6. Decision

**NO-PASS for increment 16a within its stated scope.**

F-I16A-A01, A02 and A03 are concrete counterexamples in the requested restore and coverage surfaces. They require neither embeddings nor retrieval and cannot be deferred on that basis. Killing the existing 30 mutants would not remove these counterexamples.

SC-I16A-01 remains sustained for owner-domain reconciliation. This review does not ratify a weaker retention guarantee, accept implementation, close any contract case, or supply the missing outside-family review.

## 7. Findings, null envelope, variants and tension search

**Material findings:** F-I16A-A01–A03, the sustained SC-I16A-01, L-I16A-A04, and the incomplete final regression/mutation evidence described above. No agents were launched.

**Realized results and null envelope:** I reviewed existing synthetic development results and prepared review evidence. I produced hashes and source-based counterexamples, but no new product execution results. Inspection covered authority bindings, the changed modules, relevant unchanged owners, restore orchestration, replay, credential handling, physical recovery, custody holds, coverage rendering, tests and mutants.

Materially unexamined areas include live PostgreSQL reproduction of these findings, exhaustive concurrency and crash schedules, complete secret scans, real provider transport, physical-secondary qualification, RPO/RTO at the pilot envelope, deferred serving planes and the full final regression suite. Materiality was judged against acknowledged durability, retained-content safety, authorization and truthful disclosure of lost evidence. No retention or projection behavior was changed.

**Variants:** I compared the baseline and final implementation through their diff and inspected the six reported Unix-run stages and repair reports. I selected no implementation or experimental survivor and ran no parameter, model or analysis variants. The earlier authors’ overlapping offline attempts are not counted as independent trials; their complete search history was not reconstructed. No held-out data was used by this review.

**Recorded tensions:** I searched local `workplans/active`, `workplans/archive` and `history`, using current/predecessor D1/D2 identities, F-31/F-46/F-49, restore/coverage terms, R-14, F62-07 and R64-04. I inspected the ratifications, the relevant D1/D2 clauses, the native editorial findings and the core 6.29 review’s historical tension account.

| Record | Recorded binding, asserter and status |
|---|---|
| **F-D122-01** | D1 1.22 §0.1 predecessor label; Codex/Astra review records a nonblocking editorial finding. The owner ratification carries it forward. Not closed here. |
| **F625-01** | D2 1.11 §2 unit cell; Codex review records nonblocking editorial debt. D-135 accepts that classification pending a later revision. Not closed here. |
| **R-14 / F62-07 / U1–U3** | The core 6.29 review reports earlier raised/partial recovery findings, a later closure entry under synchronous recovery, and Claude’s subsequent conditional treatment for optional backup. These historical entries were inspected through that account, not exhaustively re-audited. |
| **R64-04** | The same account records the earlier Codex recovery/erasure finding, later closure entry and renewed archive applicability. Copy obligations remain applicable. |
| **SC-I12C-01 / SC-I15B-01** | Current implementation records retain the newest-backup recovery and continuous-physical-copy questions as open. Neither is closed or broadened by this review. |

D1’s interval-disclosure requirement supports F-I16A-A02/A03; those are lower-domain conformance defects, not challenges to D1. No new material defect in accepted D1 or D2 was established within this search.

Native external issues and original owner conversations were not accessed; no connected GitHub issue-search tool was available. Historical disposition chains and unmatched terminology remain search limits. Prior memory supplied review-boundary guidance only; current candidate and authority facts were checked locally.

Because the task prohibits filesystem writes, persistence beyond this response remains with the caller. The proposed custodian is the review coordinator, in the existing increment-16a review-record home.

