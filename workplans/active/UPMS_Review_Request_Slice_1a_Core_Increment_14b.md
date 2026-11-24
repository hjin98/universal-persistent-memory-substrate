# UPMS Review Request: Slice 1a-core Increment 14b, Archive Operations

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 14b against D4 0.51, core 6.29, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.**

## 1. Scope

**Workplan increment 14** is "Deletion, purge, key destruction, archive operations". 14a built deletion, purge and key destruction, and passed its independent review. **14b, this review, is the rest:**
- `upms backup reconcile` and its scans, provider-held residuals, and **both `provider_held` exits**: retention expiry under a stated retention, and attestation when retention is unknown (F-I7-02);
- the archive triggers (schedule, missed start, orderly shutdown, after a purge) and the separate `upms-backup` process;
- a scope-key rotation command and schedule;
- the archive branches of T84, BK-1, BK-2, BK-4, BK-5, BK-7 and BK-8, with X8's result-record surface and BK-5's standing untracked-copies line;
- **the exit criterion:** every deletion surface reported with its state, and P-9 and T168 recorded against 24 h under D-128.

**Later:**
- the replica branches (PURGE-M, D2-status, BK-3, BK-6) go to 15;
- restore over a live instance and old-backup redaction restore go to 16.

Claude's brief is `.dev/runs/s14b/brief.md`. Under §4.1 no case closes here.

**Pending owner rulings.** The brief told Sol to keep current behavior on these and to localize the decision point:
- **SC-I14AR-C01 (key destruction while archives continue).** Under literal §15, every archive carries a `destroy_pending` key's wrapped form, so destruction never completes while archiving continues. The owner is asked to rule (Owner Questions 11, question 9); the recommendation is that later archives omit such wrapped forms. Sol localized the dump policy in `archive._dump_canonical_snapshot`.
- **SC-I12C-01, SC-I14A-A01 and SC-I13A-A01:** unchanged.

**The base:** 14a, which stacks on 13b, 13a, 12 and 10a. Each passed its independent review.

**Its verification on the stacked tip `91535bf`:**
- full suite: 634 of 635, then 635 after a test-setup fix that this branch also carries;
- Unix run: 295 OK, 3 skipped;
- the combined mutant run: running (421 mutants: every `c12_`, `c13a_`, `c13b_` and `c14a_` mutant and every mutant on a file changed since 10a; each against its intended tests' modules).

## 2. Who wrote what

- **Implementation:** written by GPT-6.2 Sol (OpenAI family, Codex) in the worktree `.dev/wt14b`, branch `upms-increment-14b`:
  - `3e62049`, the build, following `0234f8f`;
  - `af868ab`, Sol's fix of two test defects.
- **Claude's changes:** Claude changed no product code. Its one commit here, `07ee6c7`, cherry-picks the base's test-setup fix to `tests/test_committer.py`: since 13a, a coordination row must name a registry entry.
- **Claude's PostgreSQL run** found two failures, which Sol fixed in one round (`.dev/runs/s14bf1/`): both were test defects, with product code unchanged: a BK-7 cleanup reused the pre-restart recovery-log writer (`PositionConflict`), and `test_06` expected the session's local zone where 14b now renders UTC.
- **Reviewers:**
  - **This review (independent):** a Claude reviewer.
  - **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt14b/`.

**Reported results:**
- **Module run:** `tests.test_archive_ops`, `test_backup`, `test_keys`, `test_deletion`, `test_migrate`, `test_recovery_log` and `test_restore` gave 255 tests, OK, with PostgreSQL over TCP at `af868ab`.
- **Sol's offline checks:**
  - an anchor preflight: "617 definitions, 0 invalid anchors";
  - 31 `c14b_` mutants, of which 5 were killed offline.
- **P-9 and T168:** a PostgreSQL development test of an interrupted real E1 rewrite with purge debt against 24 h. Pilot-scale P-9 and aggregate T168 need the fixtures Sol's report names.
- **Still to run:** the full suite and the Unix run at `af868ab` (both running), and the `c14b_` mutants.
- **Conditions:** a PASS is **conditional on those runs and on every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §12.6, §12.7, §14, §15, §16, §18 to §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.5) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 14 |
| `workplans/active/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` | Owner questions 11 (question 9: SC-I14AR-C01), not decisions |
| `.dev/runs/s14b/brief.md` | `bb492bf97eb3d1aede6635953969201bcf095159b98b0a8d3f51f31ce1ede12b` | Claude's brief to Sol (untracked) |
| `.dev/runs/s14b/report.md` | `e327eac1f79fd540bb1917b5ab012a9e2c0480c91bc643f0fb48cf072e06314c` | Sol's report (untracked) |
| `.dev/runs/s14bf1/brief.md` | `eca22a03e200457fd00baedc96b1f54b7f28338962ffc55798254e83ea21c190` | Claude's fix brief (untracked) |
| `.dev/runs/s14bf1/report.md` | `33d3c75e4d2fe9b50f13b2b369f2e9b0051830a42b28c21e333a3a65c9a9b218` | Sol's fix report (untracked) |
| `.dev/wt14b/src/upms/README.md` | `bf86ec95cd48949cd9a4787f970ed2049c0756acfff00e5ccfb132e2efeb3cee` | Subject (changed) |
| `.dev/wt14b/src/upms/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` | Subject (changed) |
| `.dev/wt14b/src/upms/archive_ops.py` | `c78a0a603819666d5e0bfb089cc306ea8a7b01ab3195d5ca27c71c1760266456` | Subject (new) |
| `.dev/wt14b/src/upms/backup.py` | `7dca3328fee4c4e69db003d4b367f73231a9e2951140e828f12219580ebdbe83` | Subject (changed) |
| `.dev/wt14b/src/upms/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` | Subject (new) |
| `.dev/wt14b/src/upms/cli.py` | `0a6b767b30af5e50efbecabf989308955390ed36dc41577e95280a15fea44b94` | Subject (changed) |
| `.dev/wt14b/src/upms/daemon.py` | `f9fbb7df599c627fd07d0052ca9e345a5275ed5faa0a8b2a8b68098b28e3be84` | Subject (changed) |
| `.dev/wt14b/src/upms/deletion.py` | `3bba9b3754add489b518a22efb826a2c5afc2f8d928010a1766c6a359091c4a6` | Subject (changed) |
| `.dev/wt14b/src/upms/keys.py` | `4143541073ed6a16ab464d8110c2be0d9cd400fb35a52a2435074ca040d04b2c` | Subject (changed) |
| `.dev/wt14b/src/upms/overview.py` | `d571cba551673d60559d64e89db81a18ebe04ce50ded6466cdd0aae31f3ad9b4` | Subject (changed) |
| `.dev/wt14b/src/upms/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` | Subject (changed) |
| `.dev/wt14b/src/upms/reconcile.py` | `67b3f8ac489e3a58909826a583a9595e842c8f271333043ab65f8e45f77d0992` | Subject (new) |
| `.dev/wt14b/tests/README.md` | `347b2771bb059b0dd874e175e1d41dff9c56727c9709ba8c1244182b6f2271d0` | Subject (changed) |
| `.dev/wt14b/tests/review_mutants.py` | `0885bbbf8e2b221368b13e4547997daf86400a72878ef4f72ad6c4a81554cfe2` | Subject (changed) |
| `.dev/wt14b/tests/test_archive_ops.py` | `ef8b96b58ab6cabebe90d643c443dfe92622253a7d74445c880666c87d8469f6` | Subject (new) |
| `.dev/wt14b/tests/test_backup.py` | `d501b4a910619dbf0b4a9351d9bd9ef2406ca9f7b79e910c55856c5f1fc96e2d` | Subject (changed) |
| `.dev/wt14b/tests/test_committer.py` | `e8b203ebbe18f307d206c81ad07e7ceaa036d4045f7a86e14ed3378452c684d7` | Subject (changed) |
| `.dev/wt14b/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` | Context (unchanged in 14b) |
| `.dev/wt14b/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` | Context (unchanged in 14b) |
| `.dev/wt14b/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` | Context (unchanged in 14b) |
| `.dev/wt14b/src/upms/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` | Context (unchanged in 14b) |
| `.dev/wt14b/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` | Context (unchanged in 14b) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Reconcile and provider exits (BK-5, F-I7-02, X8).**
   - Does reconcile ever treat a copy as gone while a version may still exist?
   - Does each exit require exactly its basis: a stated retention's deadline, or the owner's attestation?
   - Are residuals and the standing notice reported truthfully?
2. **Archive operations (T84, BK-1, BK-2, BK-4, BK-7, BK-8).**
   - Do the triggers fire once each, including after a missed slot and at orderly shutdown?
   - Is `upms-backup` separated and authorized as §14 requires?
   - Does interruption leave truthful status and no claimed copy that does not exist?
3. **Rotation (§15, KMS-1).**
   - Does rotation preserve 14a's destruction rules and 13a's registry digests (reading O-5)?
   - Is the default schedule a stated choice rather than an authority claim?
4. **SC-I14AR-C01's handling.**
   - Is no erasure claimed while a copy of the wrapped form exists?
   - Is the decision point truly localized?
5. **The exit criterion.** Is every deletion surface reported with its state? Are P-9 and T168 recorded honestly as development checks, with their gaps?
6. **The tests and mutants.** Do they test what their case names claim? Would each `c14b_` mutant, if killed, show its claim?
7. **Regression** against 14a and earlier increments in `backup.py`, `archive.py`, `keys.py`, `deletion.py`, `purge.py`, `daemon.py`, `cli.py` and `overview.py`.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 14b Review (Claude)` or `# UPMS Slice 1a-core Increment 14b Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings (I-145 onward).

Then decide **PASS or NO-PASS for increment 14b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
