# UPMS Review Request: Slice 1a-core Increment 16a, the Remaining Restore Branches

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 16a against D4 0.51, core 6.29, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.**

## 1. Scope

**Workplan increment 16** is "Command line, resources, remaining restore, study machinery", where contract cases close on the assembled build. Increments 10b and 11 are not built yet: they wait on the owner's permission to download the embedding model and the pinned tokenizer. So Claude split 16 under D-147.

**16a, this review: the remaining restore branches that need neither embeddings nor retrieval:**
- owner restore commands: head selection, durable `attest-continuity` with its replay, and BK-3's serve gate over the live or serving instance;
- site loss, and node loss beyond T13 (c): T13 (d), (f) and (g), and X18's recovery per fault class;
- a matched physical base and WAL cut (15b) as a restore source, and the corruption branch;
- restore over a live instance with its archive first, RL-1 (k) to (n) on the assembled path, and T04's old-backup branch where it needs no retrieval;
- §14.4 step 4's coverage lines and step 5's tiers (D-123), for the surfaces built so far;
- §14.7 over a live instance (BK-11 (e)) and the test restore's scratch-only credentials (BK-11 (g));
- restore-scoped holds: unresolved-copy and residual holds limited to units that existed before the restore (I-154), and verified returns from transiently unreachable targets (I-155).

**Not here (16b and later):** the command line (§20), resources (§16), `tools/hostcheck` wired to `upmsd`, the study machinery, the egress-deny machinery, serving-plane restore coverage that needs 10b and 11, and the assembled closure with Appendix B's reconciliation. **No case closes at 16a** (workplan §4.1). Two recorded 15b limits stay out of scope: F-I15B-C02 (store-proportional work under the commit lock) and R5-1.

Claude's brief is `.dev/runs/s16a/brief.md`.

**Sol raises SERIOUS CHALLENGE SC-I16A-01.** Claude has not dispositioned it; please do. In Sol's words (`src/upms/README.md`, after I-174):
> "A backup from before redaction can contain the original while every newer replacement copy is gone."

Sol reads core 6.29's T04 as requiring the retained bytes to survive a proven old-backup restore through the replacement. D4 §§14.1 and 14.4 supply offsets and identities, BK-1 expects a post-cut replacement to be reported missing, and X12 asks for it to be re-established. 16a applies the logged barrier and reports the missing reference for a pre-redaction cut, and checks byte-exact retention for a cut that already holds the replacement.

## 2. Who wrote what, and the commits

**Implementation.** GPT-6.2 Sol (OpenAI family, Codex) wrote it in a fresh session in `.dev/wt16`, branch `upms-increment-16`, from `621b508` (15b's passed state). **The subject is `621b508..cfe9873`:**
- `6427eb8`: the build;
- `ba89de4`: fixes from Claude's first Unix run (16 failures): a missing import on the missing-standby path, the physical reader's retention deadline, and four regressions in existing tests (`set_permissions`, `holds_keys`, the segment catalogue, a history fixture);
- `dca5e9b`: the owner's replica disable completes local recovery before returning (a stale start-up gate refused archive-mode work), and allowlisted step and reason fields on restore and log refusals;
- `7a0c291`: **a 15b writer defect**: a published physical bundle's cut could lie beyond the last complete WAL record archived. The writer now emits a payload-free record and waits for the covering segment before publishing;
- `1e2f58f`: wait for physical recovery to end before migrating. With `hot_standby=off`, `pg_ctl -w` accepts the postmaster's `standby` status, so the first connection was refused while WAL replayed (Claude's diagnosis, confirmed by Sol in the PostgreSQL 16 binary);
- `cfe9873`: T13 (f)'s fixture uses the `per_session` binding, which D4 §4.3 requires for stable-ID resumption. Tests only.

**Claude's changes.** No product code. Claude ran the suites, diagnosed the `pg_ctl` readiness defect, and wrote Sol's five fix briefs (`.dev/runs/s16af1` to `s16af5`).

**Reviewers:**
- **This review (independent):** a Claude reviewer.
- **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt16/`, at `cfe9873`.

**Reported results:**
- **At `6427eb8`, the whole suite over Unix sockets:** 748 tests, 7 failures and 9 errors. All are repaired in `ba89de4` to `cfe9873`.
- **At `ba89de4`, seven modules over Unix sockets** (`test_restore_assembly`, `test_daemon`, `test_archive_ops`, `test_index`, `test_replica`, `test_restore`, `test_backup`): 327 tests, 6 failures in `test_restore_assembly`.
- **At `7a0c291`, `test_restore_assembly` and `test_replica` over Unix sockets:** 87 tests, 3 failures; all of `test_replica` passes with the writer change.
- **At `cfe9873`, `test_restore_assembly` over Unix sockets:** 28 tests, **OK**.
- **Running at `cfe9873`:** the 30 `c16a_` mutants over Unix sockets in six shards, with the whole suite as the control.
- **Sol's offline checks:** `py_compile` of 98 files; "728 definitions with zero invalid anchors"; 118 offline tests collected, 101 passed, 17 skipped (PostgreSQL).
- **Still owed:** the 30 `c16a_` mutants over Unix sockets.
- **Conditions:** a PASS is **conditional on every `c16a_` mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§4.3, §5.2, §6, §12.6, §12.7, §14 in full, §15, §18, §21, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7, restore; T04) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (T13, RL-1, X18, T04, T156, BK-1 to BK-11) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.5) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 16 and §4.1 |
| `workplans/active/UPMS_Owner_Questions_12_2026-11-24.md` | `5c194b6d8bc8b80896e9525c87b36b0bcf5c497af08a81d0863c633335a2ed99` | Owner questions 12, not decisions (§9: the 16a/16b split) |
| `.dev/runs/s16a/brief.md` | `2c554bc7a2c6c31a22502572cc3df14f13e62c0bf57cf8fbe7f4cbd786985791` | Claude's brief to Sol (untracked) |
| `.dev/runs/s16a/report.md` | `e6be4d0991a1e14d85d0fd2aad35cb423b931f1001432e6e2284a3de19aa1a2b` | Sol's report (untracked) |
| `.dev/runs/s16af1/brief.md` | `4e4e5eb7557b2602390124a84b86bac07dc8d3b77af84bc812057eaeacc0017d` | Claude's fix brief (untracked) |
| `.dev/runs/s16af1/report.md` | `b130da8b7e2af138f9b09574e1fed06209de619667684524ed966eec724f08f4` | Sol's fix report (untracked) |
| `.dev/runs/s16af2/brief.md` | `10c1ac020c8ab7bdb8e1d38329092527d3971a789369867923b40195c37abe77` | Claude's fix brief (untracked) |
| `.dev/runs/s16af2/report.md` | `67936703ea4a255320d5c39e2fd07456deb9fac6017660336c9a69422fe44b44` | Sol's fix report (untracked) |
| `.dev/runs/s16af3/brief.md` | `3805252528bc1c6b39327df1c9f0bac0cbc4ed8dca7f6d46a1e5d17577959bf5` | Claude's fix brief (untracked) |
| `.dev/runs/s16af3/report.md` | `d3e9b567a686bf569cbfbd634c8eb9dfaafa9ee421b7bd4f22d511781071fc03` | Sol's fix report (untracked) |
| `.dev/runs/s16af4/brief.md` | `9306d17874ffe5fe068e181bfb0b7005456e64cf3020d423a1a54be45d7826d1` | Claude's fix brief (untracked) |
| `.dev/runs/s16af4/report.md` | `cee7557e7e91435c86f9c739997efd2cfcfe098ad558b3a0e33b6777a9dc6f3a` | Sol's fix report (untracked) |
| `.dev/runs/s16af5/brief.md` | `88d4563d582436814388e626df2e89c70bf57d19d82dc4eeed44d5026a0681fe` | Claude's fix brief (untracked) |
| `.dev/runs/s16af5/report.md` | `c232d94e8247acc505afd02fa07048a6bccc83e4f3aba549adaf28e41b05e636` | Sol's fix report (untracked) |
| `.dev/wt16/src/upms/README.md` | `f4ba58ba076ec6e9fd80b599f317b6e8b97730fc8e676f2276077e42c98ccf13` | Subject (changed) |
| `.dev/wt16/src/upms/archive.py` | `dee2b9c5271f7b5ea4f473aa5722e476a8bff99754bf638cd00c084f40a77979` | Subject (changed) |
| `.dev/wt16/src/upms/archive_ops.py` | `ffbcbe064028d398ff6fba78c85d09f01efaa255efa2c155f14ceae363bbbd86` | Subject (changed) |
| `.dev/wt16/src/upms/backup.py` | `d336a1654d4ca8e6e1310fa3f2c6bdfd291eb5df3da6998801807d18910c3bf9` | Subject (changed) |
| `.dev/wt16/src/upms/backup_worker.py` | `bb7944248cb7d5ab842bf901534e108fb65f0ee53d1cf486425281bdc44c446d` | Subject (changed) |
| `.dev/wt16/src/upms/cli.py` | `b224b7e6df58c6b73e0c1c9c4426bbd7c43580cba54eeab00d20857984249c05` | Subject (changed) |
| `.dev/wt16/src/upms/daemon.py` | `97d7b038772d2b196e43e97641356b53aa971d3824d2e2b15b2356b042a7a5f8` | Subject (changed) |
| `.dev/wt16/src/upms/db/migrate.py` | `0d20db9ffd24f2911c5a153c579b20b47f5cb6140a6cc56c80a5d6fef6a372e5` | Subject (changed) |
| `.dev/wt16/src/upms/db/migrations/0019_restore_assembly.sql` | `2cf271d285c025bf73e06ca53651e150a5d79bd8292cc43908008a3a446ec86f` | Subject (new) |
| `.dev/wt16/src/upms/deletion.py` | `90ad49fca7beb996ed4f883aa8c6540f40c35675f9e8109ed7edb8f7e7394538` | Subject (changed) |
| `.dev/wt16/src/upms/delivery.py` | `8bbf6d2425d75c631638a4f44643680dd35e8c3164718f289790791493dfecac` | Subject (changed) |
| `.dev/wt16/src/upms/errors.py` | `f93a4761f77427e733a30bb819bda9648870ddffe0b38c3dfc4515c80b9fa55f` | Subject (changed) |
| `.dev/wt16/src/upms/history.py` | `d1753853f83fd10e647ab6deba4aac200b1471cd1b7b8108244fd231d261ad28` | Subject (changed) |
| `.dev/wt16/src/upms/keys.py` | `d0af4d0c53713a31ce3d3288204d4256b3188a0e5282a2c6fa334c4621b2bd05` | Subject (changed) |
| `.dev/wt16/src/upms/logged.py` | `70f4feef297b2a40c2d267e38160b3e5fb86f709a49dcbeb25817381e8d7264f` | Subject (changed) |
| `.dev/wt16/src/upms/overview.py` | `63460590851ad3d7e41f4b0d49d8ab9c8c1bc35318ed641aefe90303c3f6ea00` | Subject (changed) |
| `.dev/wt16/src/upms/physical_restore.py` | `a2bc57a61ad82a50ceda5ae549ab3853fff85c636ffd5e02b5298656ee929536` | Subject (new) |
| `.dev/wt16/src/upms/reads.py` | `4c7001e43b5bbd0adea95040618cffb7e5caf450277bb860ce26411e0afafd14` | Subject (changed) |
| `.dev/wt16/src/upms/reconcile.py` | `705fd3ee3fe07bad33808e62d374f7e569f4ed4b67fa1065f8d00e7f0a6994ea` | Subject (changed) |
| `.dev/wt16/src/upms/recovery_log.py` | `04f9485696dc55ea7e08d1edc5da80c0339d230a48042532a440af10b22ae259` | Subject (changed) |
| `.dev/wt16/src/upms/replica.py` | `f64c5b93399e93cf88e3704106d3795da1b7b65d3abf22ac065762803fe0ff46` | Subject (changed) |
| `.dev/wt16/src/upms/replica_backup.py` | `392a41ccd0148f259836582f960bee5cc803e5606d7772008bcea309a8a26507` | Subject (changed) |
| `.dev/wt16/src/upms/restore.py` | `2a249fa57f3f9af62189a3aeeb4c2a5ab769cf1cbbab11e028e6549267bb6ade` | Subject (changed) |
| `.dev/wt16/src/upms/restore_command.py` | `37b8c672dd4e8ad9de27abc5e42a57e5b2acd18171e367a9483736fce556dd6f` | Subject (new) |
| `.dev/wt16/src/upms/restore_coverage.py` | `33882eedc05bd21bc14b10d71f96c90ea94c036f2ba6526aa82367b64f56c1aa` | Subject (new) |
| `.dev/wt16/src/upms/scope_controls.py` | `53937a8101d6bdaf693b1c7eab3eb5ae408b0a64f5e90997e1c0ea25f9dd19b8` | Subject (new) |
| `.dev/wt16/tests/README.md` | `007e2531c8dde664c992db24a431f334421703b0fae4993c3b160ca39a48fcc8` | Subject (changed) |
| `.dev/wt16/tests/review_mutants.py` | `a10b953a806e8c58f3d064e10b7aac6328bf20f805e37b1601af5a0bf65ffdea` | Subject (changed) |
| `.dev/wt16/tests/test_daemon.py` | `679e00cf77683ec4dfd029aebbf873ca081f60b1f8fbaf2756732fb78c4d9216` | Subject (changed) |
| `.dev/wt16/tests/test_migrate.py` | `2b440a414e8c8d199f60e15aac5100c29cf067fa85edf1175b7ea0fa38bcdace` | Subject (changed) |
| `.dev/wt16/tests/test_replica.py` | `07b51d8f314e168188b719b83635e1968cf8c24a289ab1ed9c0417515583b02d` | Subject (changed) |
| `.dev/wt16/tests/test_restore_assembly.py` | `8f680acabee17b2a6111fb56710192d1dbf7a26c6ada2d9aa2e848fca94c3f50` | Subject (new) |
| `.dev/wt16/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in 16a) |
| `.dev/wt16/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` | Context (unchanged in 16a) |
| `.dev/wt16/src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` | Context (unchanged in 16a) |
| `.dev/wt16/src/upms/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` | Context (unchanged in 16a) |
| `.dev/wt16/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in 16a) |
| `.dev/wt16/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` | Context (unchanged in 16a) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Head selection and continuity (§14.4 step 2, BK-3, I-169).** Can a restore serve from a head that is not proven, or from a quieter replica without the owner's affirmative, durable attestation? Does a newly visible marker or an unknown answer keep it closed? Does replay recreate the observation from the authenticated log entry alone?
2. **Live replacement (§14.4, §14.5, §14.7, BK-1, BK-11 (e), I-170).** Is the archive of the live instance verified and published before the replacement? Do the live credentials stop authenticating at the renames, and only the re-authenticated confirmation proceed? What happens at a crash during the cutover, or during the temporary target registration?
3. **Physical recovery (§14.3, T13 (d) to (g), X18, I-171).** Are the base, WAL, key inventory and payloads verified as a matched cut before serving? Does a promoted node or site require what §14.3 requires? Is the lost standby's degraded protection truthful?
4. **Replay and retries (§6.2, §14.2 (d), RL-1 (k) to (n), I-172).** Is every entry decided once, against the right state? Can an old confirmation token authorize a new deletion after the restore?
5. **Scratch restore (§14.7, BK-11 (g), I-173).** Do generated credentials and the server key stay inside the scratch job, and is the live instance untouched at every observation point?
6. **Restore-scoped holds (I-154, I-155, I-174).** Is the fence sound: can a unit created after the restore keep a hold forever, or one created before it lose a hold it needs? Can a returning archive regain current status without verification?
7. **Coverage lines and tiers (D-123, §14.4 steps 4 and 5).** Are recorded gaps surfaced and never invented?
8. **SC-I16A-01.** Is it a real defect in accepted authority, a design choice the implementation can make, or a limit? Is no redacted content served from a pre-redaction cut?
9. **Tests and mutants.** Do they test what their case names claim? Does the branch inventory over-read what is realized?
10. **Regression** in the shared modules (`archive`, `backup`, `deletion`, `keys`, `logged`, `recovery_log`, `replica`, `restore`, `daemon`, `reads`, `history`, `overview`, `delivery`), in archive mode (the pilot) as well as replica mode.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 16a Review (Claude)` or `# UPMS Slice 1a-core Increment 16a Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings (I-169 onward).

Then decide **PASS or NO-PASS for increment 16a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
