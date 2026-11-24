# UPMS Slice 1a-core Increment 16a Review (Claude)

## 1. Reviewer, harness, date

- **Model family and name:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). This is outside the author's family (GPT-6.2 Sol, OpenAI).
- **Harness:** Claude Code (Agent SDK), as a read-only subagent. I launched no further agents or tools beyond read-only shell, git and grep.
- **Date:** 24 November 2026.
- **Subject:** `.dev/wt16` at `cfe98733cd5809c8bc9267000ef9264143bb7049` (branch `upms-increment-16`, clean working tree). Diff `621b508..cfe9873`: 32 files, +3955/−251.
- **Independence:** I did not open `workplans/active/UPMS_Slice_1a_Core_Increment_16a_Astra_Review.md`. A grep for `SC-I16A-01` showed that it exists. I did not read it.

## 2. Files and hashes checked

The review request itself: `5a4c56435ebbcbdcbfe63fe6f5629535289941b4faf4d8f02bf0847497702b56`, which matches.

All 57 entries in the request's §3 table match (`sha256sum -c`, no mismatch):

```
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

## 3. SERIOUS CHALLENGE

**My own:** none.

**Disposition of Sol's SC-I16A-01 (pre-redaction cut).** It is upheld in part, as a D4/evidence clarification. It is not a defect in core 6.29 (D3) and does not block 16a.

- **What the authority says.** Core 6.29 T04 says "restore an old backup: retained spans survive only via the replacement". Read alone, that could cover a cut taken before the redaction. Evidence 1.53, Appendix B row C-14.1-7, narrows it: T04's old backup holds no replayed redaction, and the redaction-in-RPO-window trajectory belongs to X12.
  - BK-1 then expects a post-cut redaction's missing replacement payload to be listed in `missing_references`.
  - X12 expects "the redaction's replacement and barrier are re-established".
  - Core §12.4's restore closure accepts "missing since restore ⟨id⟩" with disclosure.
  - D4 §14.1 keeps only offsets for a `redaction`. §14.4 step 3 applies an effect "from its replayable state and allocated identities". It says nothing on whether the replacement must be re-derived from the original's restored bytes, or how its new key, language tags and provenance would be made.
- **Where the real tension is.** It is between BK-1 ("listed missing") and X12 ("re-established"), with D4 silent on re-derivation. It is not between the core and the implementation. Route it to the D4/evidence owner. That owner decides one of two things:
  - (a) a pre-redaction-cut replacement is re-established as an identity listed missing since restore, with BK-1 and X12 wording reconciled; or
  - (b) deterministic re-derivation is required, and D4 specifies the key, frame, language tagging and provenance mapping.

  D3 needs to be consulted only if the owner reads T04's "old backup" as including pre-redaction cuts.
- **Is redacted content served from a pre-redaction cut?** No, by code reading. The safe half holds:
  - replay's `Barrier.apply_decided` → `_restore_deletion` (`lifecycle.py:306–330`) recreates the redaction's deletion row;
  - `deletion._block` (`deletion.py:401–409`) recreates the tombstone on the original's units;
  - `_purge_tombstoned` (`restore.py:763–775`) purges those payloads before serving.

  No test exercises this trajectory (F4).

## 4. Findings

**F1 (Medium; contract counterexample). A proven archive restore into a fresh instance records no gap, so captures made after the archive's cut go missing silently.**
- *Where:*
  - `restore_command.py:543–545`: `gap_end` is `guard["cut_at"]` for a live replacement, `now` when replacing a stopped instance, and `None` otherwise;
  - `restore.py:380` (`gap` stays `None`);
  - `restore.py:462–464`: `attest_continuity` sets `unproven_interval = NULL`;
  - `restore.py:599`: `gap_interval = interval_json(interval or gap)` becomes `NULL`.
- *Counterexample:* run BK-3 (iii) with one acknowledged `capture_direct` after archive A.
  1. Lose the machine.
  2. Run `upms restore --archive A --kit K --replica-log …`.
  3. The owner attests `yes`, and the proof is `proven`.

  The capture, which is not a logged operation, is gone. Yet `restore_record.gap_interval` is NULL, `gap_lines` returns nothing, and status, expand, history and overview show no "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing" line. This violates:
  - D4 §14.4 step 4 and core §12.4: every coverage line and history read the gap could affect must carry the line;
  - T13: "a restore record names the fault class and gap".

  The implementation is also inconsistent with itself. The live-replacement and stopped-corruption paths both record a gap for a proven restore. The `test_BK3_iii…` test makes no assertion about the gap.
- *Repair:* for every non-test archive restore, set `gap_end` to the restore's start. Alternatively, have `attest_continuity` keep `[cut_at, attestation time)` as `gap_interval` instead of clearing it. Add a gap assertion and a mutant to BK-3 (iii).

**F2 (Medium; an unrecorded reading that destroys data). An archive restore over an existing but stopped instance, with `--fault-class corruption`, skips both the live owner's re-authentication and the archive-first step. It then deletes the replaced directory.**
- *Where:*
  - `restore_command.py:537`: `if replacing and guard is None and (args.fault_class != "corruption" or pg_running(cfg))` lets this case through;
  - `restore_command.py:487–488` and `455–470`: `cleanup_retired` runs `rmtree` on the old directory right after the exchange.
- *Counterexample:*
  1. Stop `upmsd`, or let it die with PostgreSQL stopped, in the pilot's archive mode.
  2. Run `upms restore --fault-class corruption --archive A --kit K` and type `yes`.
  3. No live-credential prompt appears and no local archive is written.
  4. The live data directory is retired and removed. It held unlogged captures committed after A's cut and was the only copy of them.
- *Authority:* D4 §14.4 step 1: over a live instance whose positions are later than the archive's, the owner must confirm and a local archive is written first. D4 §14.7 (Authorization) and BK-11 (e) add that the confirmation is by re-authenticated direct entry with the live credential. I-170 does not record the stopped-instance exception.
- *Physical corruption route:* `physical_restore.py:286–288` and `322` also delete the replaced cluster at the exchange. D4's base-plus-WAL corruption bullet does not require archive-first, so there only the retention question applies.
- *Repair (bounded):*
  - Record the reading and route "live instance" to D4.
  - Until D4 decides, either refuse unless the owner's credential verifies against the stopped instance's stored hashes and an archive of it is written (or attempted and the failure reported), or skip `cleanup_retired` for this path.
  - If the retired directory is kept, report it in status and protection as a retained local copy until the owner removes it.

**F3 (Medium; crash during cutover). After a hard stop, replacement staging is never cleaned up and never listed as custody.**
- *Where:*
  - `restore_command.py:521–556` (`_published_name`, staging `.⟨data⟩.restore-⟨id⟩`; cleanup only in `finally`);
  - `physical_restore.py:283–327` (same pattern);
  - compare `_test_work` (`restore_command.py:575–597`), which does sweep stale scratch jobs.
- *Counterexample:* SIGKILL the restore job after `_stage_archive` returns (state `replaying`, `stage_only=True`) and before `_publish`. The sibling directory keeps:
  - the decrypted canonical cluster;
  - the key store, with scope keys, log key and new server key;
  - the payloads, including those of units whose tombstones exist only in the log and would be purged by replay that has not yet run;
  - possibly a running staging PostgreSQL.

  The next restore picks a new identity, and `cleanup_retired` removes only the directory its marker names. Deletion status never lists the leftover. A deletion can therefore reach `complete` while a decryptable copy that UPMS itself wrote remains, against core §12.4's `complete` condition.
- *Repair:* at the start of the next restore and of `upmsd`, stop and remove every `.⟨data⟩.restore-*` directory not named by a valid `.restore-retired` marker, then sync the directory. Alternatively, record staging as a custody row before the load.

**F4 (Medium; evidence gap on SC-I16A-01's safe half). Replay of a redaction over a cut taken before the redaction is never tested.**
- *Where:* no test in `tests/test_restore_assembly.py`, `test_restore.py`, `test_lifecycle.py` or `test_deletion.py`. The inventory rows at `tests/README.md` (T04 row; "Remaining evidence" T04 row) and the README's SC text state the barrier-and-missing-reference behaviour as realized.
- *Counterexample:* removing the `_restore_deletion` call in `Barrier.apply_decided` (`lifecycle.py:316–317`) would fail no listed test. `c16a_drop_restored_redaction_replacement` covers only a cut that already holds the replacement.
- *Repair:* add a test that does capture X, archive A, redact X, then a proven restore of A. Assert:
  - the original gets `not_found_or_unauthorized`;
  - its payload is purged before the instance opens;
  - the replacement appears in `missing_references` and is rendered "missing since restore".

  Pair it with a `c16a_` mutant that skips `_restore_deletion`.

**F5 (Low; evidence gap). The refresh of continuity evidence before commit (I-169) has no test and no mutant.**
- *Where:* `restore_command.py:268–283` and `restore.py:439–443`.
- *Counterexample:* replacing `fresh = refresh_continuity(...)` with `fresh = row[0]` survives every listed test. By code reading, the refresh is correct: it takes the union of old and new markers, sets `eligible` false when a marker is at or beyond the head, and a digest change gives `revision_conflict` with the candidate updated.
- *Repair:* write a marker to a target after the offer is shown. Assert `revision_conflict`, an updated candidate with `eligible: false`, and that the restore stays closed. Add a mutant that skips the refresh.

**F6 (Low; better stated as a limit). The I-154 fence compares wall-clock times from two machines.**
- *Where:* `reconcile.py:32–49`, `deletion.py:751–754`, and the `keys.py` callers. Unit and key `committed_at` come from the lost instance's clock. `custody_at` is `restore_state.started_at`, from the restoring host's `clock_timestamp()` (`restore.py:600`).
- *Counterexample:* the restoring host's clock runs behind the lost host's by more than the time from a unit's commit to the restore. That pre-restore unit then has `committed_at > custody_at` and loses its unresolved-copy and residual holds, so a deletion of it can reach `managed_complete` while unknown copies may hold it.
- *Repair:* fence on positions instead, for example the unit or key `commit_position` against the restore record's `commit_position`. Positions are monotone within the restored instance. Otherwise, state the clock assumption as a recorded limit.

**F7 (Low). Restore-reader rclone configuration snapshots are never swept.**
- *Where:* `backup_worker.py:237–240`. The `--restore-reader` worker writes its snapshot under the namespace `⟨tenant⟩-restore` and skips `_sweep_snapshots`. The serving worker's sweep pattern does not match that namespace.
- *Counterexample:* kill a remote test restore mid-fetch. A copy of the provider credential stays in `upms-backup`'s private directory indefinitely.
- *Repair:* sweep the restore namespace under the test-restore lock at the start of each restore-reader run.

**F8 (Low; limit). Containment caused by a conflicting outcome can never end.**
- *Where:* `restore.py:704–706` (`leave` on `outcome_conflicts`), `logged.py:157–166`, and `restore.py:947–948`. `RestoreResolution._old` refuses an entry that already has a decision.
- *Effect:* a scope contained because an idempotency row contradicts a decision stays contained permanently. This is the conservative reading of D4 §14.4 step 3 and keeps entries decided once. D4 names no exit for it.
- *Action:* record it with SC-I15A-01 (manual recovery after a log conflict).

**F9 (Low; liveness limit). A restored instance that is closed pending attestation cannot open while the off-site log endpoint is unreachable.**
- *Where:* `restore.py:445–447` and `533–546` (`remote.sync()`), and `daemon.py`'s gate during `restore_pending` (only `status`, `restore_acknowledge` and `restore_attest_continuity` are admitted, so `backup_config_set` with a disable is not available).
- *Effect:* a promoted node stays closed until the endpoint returns. This is safe, but D4 §14.2 lets the owner disable the replica during an outage. Record it as a limit, or route to D4 whether a disable may precede attestation.

## 5. Disposition of the new readings

- **I-169 (head and owner evidence): accepted.**
  - `select_head` (`restore.py:283–307`) proves locally only when the log is in place and its head is at least the replica's head and every marker's position.
  - A replica candidate is eligible only when it is at least as long as the local chain and longer than every marker. A marker at the head also obstructs, which is stricter than D4 and conservative.
  - The attestation is a typed, logged `attestation` entry. It is committed before the state is set to `replaying`, and a retry with the same request identity resumes it.
  - "Unknown" and ineligible answers stay closed. A physical restore cannot be acknowledged unproven.
  - `Continuity.apply` recreates the observation from the entry alone, which the second restore in BK-3 (iii) shows.
  - Caveat: F5.
- **I-170 (cutover and credentials): accepted for a running live instance, subject to F2 and F3.** Verified on this path:
  - re-authentication through `_backup_reauthenticate`;
  - admission quiesced, with refusals for active requests, outstanding sends, and archive targets inside the replaced directory;
  - a verified, `current` guard archive before `shutdown()`;
  - the directory exchange via `renameat2`;
  - pending credentials renamed by the replacement's `authenticator.start` before it serves.

  The temporary-target limit is properly disclosed.
- **I-171 (physical custody and recovery): accepted within the trusted 15b repository format.** Verified:
  - the cut descriptor, the single-timeline WAL-range binding, `pg_verifybackup`, and the WAL segment names and sizes;
  - the recovered position equals the cut;
  - the key inventory equals the snapshot exactly;
  - every live payload decrypts under its unit key with the unit identity as associated data;
  - a halted standby, the mirror, the log endpoint and the KMS are required for promotion;
  - credentials are replaced only when the server key is absent, which needs the matching kit;
  - protection stays degraded until the owner rebinds or disables.

  The age envelope authenticates the recipient, not the writer, which the README's "trusted repository" bound already covers. Caveat: F9.
- **I-172 (decisions and retries): accepted.**
  - Replay contains entries with no outcome row, and those whose row conflicts or cannot be read.
  - `historical_confirmation` (`deletion.py:225–250`) applies only to a request recorded before the restore, of the same principal and session. It returns the stored result through the idempotency digest, which covers the old token bytes, so the old token cannot authorize a new deletion: a new `request_id` falls through to token verification under the new server key.
  - Caveat: F8.
- **I-173 (scratch restore and serving): accepted.**
  - Server key, secrets and pending files stay under the job directory: `_scratch` places, the `key_store` derived from `data_dir`, `stage_only` with no renames, and no unresolved-copy row.
  - Replay and purge run in scratch, and stale jobs are swept.
  - The tier report shows E0 available, E1/E2 tied to readiness, and A unavailable.
  - Gap lines are reported tenant-wide, which over-reports rather than invents and is acceptable pending D-123.
  - Caveats: F1 (missing gap) and F7.
- **I-174 (custody boundary): accepted, with F6 stated as a limit.** The creation-time fence is applied consistently in `_copies`, `inventory_copies`, `destroy_retired`, `reclaim_scope_wrappers` and `destroy_scope_key`. A missing creation row keeps the hold. A returning archive becomes `current` again only after `verify_signed_copy` over the fetched bytes matches its archive identity.

## Decision: NO-PASS for increment 16a within its stated scope

This rests on concrete counterexamples in 16a's own scope:
- **F1:** §14.4 step 4's gap line is missing for a proven archive restore.
- **F2:** restore over an existing instance skips the archive-first step and the live re-authentication, then destroys the data.
- **F3:** a crash during cutover leaves untracked decrypted staging.

Each has a bounded repair. F4 should be added with the F1 repair. F5 to F9 are low severity or limits.

**What I checked and found sound:** every area of §4.1–§4.7 and §4.10 not named in these findings, as reported in §5.

**Two further conditions on any later PASS:**
- the request's own condition, that every `c16a_` mutant is killed by its intended test (still owed);
- the new tests for F1 and F4, and for F2 if it is repaired.

## Closing questions

- **Material findings:** F1 to F9 above. I launched no tools or agents besides read-only commands.
- **Realized results:** I produced and ran none, and prepared no gate evidence. I reviewed the reported results only as claims in the review request and the tests README. No test, mutant or PostgreSQL process ran.
  - *Examined:* the full subject diff of `restore.py`, `restore_command.py`, `physical_restore.py`, `daemon.py`, `deletion.py`, `keys.py`, `reconcile.py`, `backup.py`, `backup_worker.py`, `replica_backup.py`, `logged.py`, `recovery_log.py`, `scope_controls.py`, `restore_coverage.py`, `history.py`, `reads.py`, `overview.py`, `archive.py`, `archive_ops.py`, `migrate.py`, migration 0019, `cli.py` (restore parts) and both READMEs; the `c16a_` mutant list; about two-thirds of `test_restore_assembly.py`.
  - *Authority read:* D4 §§14–15, core §§12.4, 12.5, 12.7 and T04, evidence T04, T13, T156, RL-1, X12, X18, BK-1, BK-3, BK-5, BK-11 and Appendix B C-14.1-7, profile §3.5, workplan increment 16 and §4.1, and the brief.
  - *Not examined:* the `test_replica.py`, `test_daemon.py` and `test_migrate.py` diffs; the `errors.py` and `delivery.py` details beyond the failpoint list; Sol's reports and the fix briefs s16af1–5 (hash-checked only); D4 §§4.3, 5.2, 6, 12.6–12.7, 18, 21 and 24 in detail; evidence V/W/X extensions and F-MODE/F-REMOTE; Astra's review (deliberately).
  - *Writes:* none to the repository. Two transient files went to the session's sandbox temp directory: a hash list for `sha256sum -c` and a copy of the daemon diff.
- **Variants evaluated:** none. I evaluated no analysis, pipeline, model or parameter variants and made no changes.
- **Tensions against D1/D2:** no judgment here relies on accepted D1 1.22 or D2 1.11. All of it rests on D4 0.51, core 6.29, evidence 1.53 and profile 0.60. For SC-I16A-01 I searched `workplans/` and `history/` for "SC-I16A-01" and "pre-redaction", and `history/SEMANTIC_EVOLUTION.md` for "redact". The only hits were the review request and Astra's review, which I did not open. I found no recorded tension. I did not search D1 or D2 documents themselves.
