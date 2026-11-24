# UPMS Review Request: Slice 1a-core Increment 14b, Repairs (Round Two)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-one repairs of increment 14b and decide as stated in §5.** The scope, the authority and the pending owner rulings are as in the first request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md`.

## 1. What changed

Both first-round reviews were NO-PASS:
- **the independent Claude review:** F-1 (blocking) to F-7;
- **Astra:** F-I14B-A01 and F-I14B-A02.

Claude decided the repairs under D-147 (`.dev/runs/s14br1/brief.md`). Sol made them in one round, in commit `ac3de17`, which follows `af868ab` in `.dev/wt14b`.
- **Repaired:** F-1, A01, A02/F-2, F-3, F-5 and F-7.
- **Recorded as readings or limits:** F-4, F-6, the stuck `unreachable` state, I-145's attestation-only exit for untracked copies, and the 365-day rotation as a proposed D4 §22 default.

Claude changed no code.

## 2. Results so far

- **Base, at `af868ab`:**
  - the full suite: 656 tests, OK, 10 skipped (TCP);
  - the Unix run of 11 modules: 424 tests, OK, 3 skipped.
- **At `ac3de17`:**
  - `test_archive_ops`, `test_backup`, `test_keys`, `test_deletion`, `test_overview`, `test_migrate`, `test_recovery_log`, `test_restore`, `test_lifecycle` and `test_credentials`: 338 tests, OK, 2 skipped (TCP);
  - **still running:** the full suite and the Unix run;
  - **owed:** the `c14b_` mutants.
- **Sol's offline checks:** "626 mutant definitions, 0 invalid anchors"; 6 selected mutants killed offline.
- **Conditions:** a PASS is **conditional on those runs and on every mutant being killed by its intended test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` | `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Claude_Review.md` | `4b30940479be84f7412d372f4d5ebf0d0efe02338c50daaebf8822314b364308` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` | `052bdb2f86489caa4a9ef357bedfc415481b7277c55a10cbae974d2a891cbf00` | First-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/runs/s14br1/brief.md` | `319f9dda0dc5959a4fe76119e39a00e5a1ed46633b14aa62e5dfbae768540c67` | Claude's repair brief (untracked) |
| `.dev/runs/s14br1/report.md` | `c9f540d4c3eb53a3c1c09b92210b16396ac8fc00b840d3079510ca2286ba7c44` | Sol's repair report (untracked) |
| `.dev/wt14b/src/upms/README.md` | `ece38a346926e80a449a7492427deeebdbba4cf832ffe052dfa8191175d72f2c` | Subject (changed) |
| `.dev/wt14b/src/upms/archive_ops.py` | `2271f3cda750864b081ff706e94b4862ad2c7de4e7c862557d190d3837c382b5` | Subject (changed) |
| `.dev/wt14b/src/upms/backup.py` | `32f6162fe8997b21b7a3e636301393ce44ba328e197f6febbff3daa7345e5b1a` | Subject (changed) |
| `.dev/wt14b/src/upms/cli.py` | `5aa27864c1878707cd4ba47aa79fcf63ffa61bb196b040d92587f537eb4f1bdc` | Subject (changed) |
| `.dev/wt14b/src/upms/daemon.py` | `ff19cfb62e07d029c9163ff4e393faaa32fa5bf8e770865063d679d0c64e8361` | Subject (changed) |
| `.dev/wt14b/src/upms/deletion.py` | `eeb455c7a5758cae955331c812916a6255df87478a5352af975b4ac088137a63` | Subject (changed) |
| `.dev/wt14b/src/upms/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` | Subject (changed) |
| `.dev/wt14b/src/upms/overview.py` | `cf139daf679d0311821897613a96667e4f5822c0c7ad72520267bc5ee2a95448` | Subject (changed) |
| `.dev/wt14b/src/upms/reconcile.py` | `36232702167a8a173a4205617a4d5c4bf28adf62663e6be83344e3088ee7a15a` | Subject (changed) |
| `.dev/wt14b/tests/README.md` | `ca87f37d0e5f2d90cb51bcc34ba39d1ac8133e9bc4309eeeffab5bfd5ad6a408` | Subject (changed) |
| `.dev/wt14b/tests/review_mutants.py` | `656677509892fe9f7c4dfc3969ef57676940d590f519ad35b1546c3e8685197d` | Subject (changed) |
| `.dev/wt14b/tests/test_archive_ops.py` | `8c423caf79973d6bb954636e8b5a7093a9900e26831c4aecc4d51b8c580c6837` | Subject (changed) |
| `.dev/wt14b/tests/test_overview.py` | `a56ef8b7bc04bf005a3541c3307ac780a59d92aad066467875549d827c345796` | Subject (changed) |
| `.dev/wt14b/src/upms/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` | Context (unchanged in this round) |
| `.dev/wt14b/src/upms/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` | Context (unchanged in this round) |
| `.dev/wt14b/src/upms/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` | Context (unchanged in this round) |
| `.dev/wt14b/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` | Context (unchanged in this round) |
| `.dev/wt14b/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` | Context (unchanged in this round) |
| `.dev/wt14b/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. Is each repair complete at its cause?
   - **F-1:** every attestation path is re-authenticated and owner-attributed, including on replay.
   - **A01:** no supervision read can see an uncommitted transaction, and maintenance survives.
   - **A02:** the warning shows on a never-configured instance.
   - **F-3**, **F-5** and **F-7:** each as the brief decided.
2. Does any repair introduce a regression? In particular:
   - can the new read connections observe a torn or stale state that misleads a trigger;
   - does the backoff ever suppress a due archive;
   - does re-authentication break replay or restore?
3. Are the new tests and mutants aimed at their claims?
4. Are the readings and limits honest and adequate, or does any limit hide a defect that needs repair now?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 14b Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 14b Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each first-round finding: closed, partly closed, or open;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 14b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
