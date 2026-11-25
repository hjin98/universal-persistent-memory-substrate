# UPMS Review Request: Slice 1a-core Increment 16b, Second Repairs (Round Three)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-two repairs of increment 16b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md`.

## 1. What changed

**The round-two reviews:**
- **The independent Claude review: PASS, conditional.**
  - N1 (Medium, fail-closed): a sample's age was counted from the start of its walk, so a slow walk yields stale samples.
  - N2 (Low): host-check report bounds.
  - N3 (Low): a descendant's own seccomp filter could hide an attempt.
- **Astra: NO-PASS.**
  - F-I16BR-A01: archive snapshot admission keeps a private, stale allocation sample.
  - A02: host-check timeout recovery destroys pending child collection.
  - A03: Claude's runner could record unittest's summary line instead of the failing assertion.

**The repairs.** Claude decided them under D-147 (`.dev/runs/s16br2/brief.md`). Sol made them in `5dcf8ef`, in a new worktree `.dev/wt16b2`, branch `upms-increment-16b2`, from `93ab241`:
- **A01:** archive and physical-base snapshot admission check the current shared sample, the outstanding charges and the host reserve.
- **A02:** a stalled report channel is retired while its supervisor keeps collecting its children. The fallback report keeps the pending-child disclosure.
- **N1:** a sample's age counts from the walk's completion. `upms status` reports `walk_seconds`.
- **N2:**
  - the report clock starts after the supervisor's readiness, with a separate 10 s readiness bound;
  - an on-demand check during a run waits two intervals.
- **N3:** the guard counts and refuses filter installation via `seccomp` and `prctl(PR_SET_SECCOMP)`.
- **Records:** readings I-186 and I-189 updated, I-190 added; 10 `c16br2_` mutants.

**Claude's change (A03):** the guard-mutant runner `.dev/wip/c16b/inplace.py` now:
- takes each failing intended test's exception line from its own block, before unittest's summary;
- counts a row whose only intended failure is a compiler or setup error as a setup failure, not a kill;
- records the unmutated `guard.c` and test-file hashes.

**The superseded run at `93ab241`** (suite and mutants) was stopped before completing, because these repairs changed its files.

## 2. Results so far

- **Running at `5dcf8ef`, over Unix sockets:**
  - the whole suite alone;
  - then 69 class-scoped `c16b`/`c16br1`/`c16br2` mutants in six shards;
  - then the 9 `guard.c` mutants on copies.
- **Conditions:** a PASS is **conditional on the whole suite passing and every mutant being killed by its intended test**. A mutant whose test is skipped on this host is reported as unverified, not as killed.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/`, `tests/` and `tools/` path below is under `.dev/wt16b2/`, at `5dcf8ef`; the subject diff is `93ab241..5dcf8ef`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` | `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` | `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` | `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056` | First-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b_Repairs.md` | `4ae28d34423c8a17de0cd04c874a7f2f42f6168b16d0202e6e99d9e2c44fef60` | Second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Repairs_Claude_Review.md` | `a74b584c9d37a1f565c186ad5ed766ead23962c9d3677fcd5ec48f98ded33a7d` | Second-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Repairs_Astra_Review.md` | `59434e12625c042469e9261686d71012374efa9446972a7458b561b043ffdcb6` | Second-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.1, §3.4) |
| `.dev/runs/s16br2/brief.md` | `7ee733e443bfcdb4ffe48828992d9a90f743b6df15bbc1ffa585e84eb4ffbc40` | Claude's second repair brief (untracked) |
| `.dev/runs/s16br2/report.md` | `2e2e82de99e12f5d3befc1f15406500a64909fbfb4ccc7a68ef2eba97eb78523` | Sol's second repair report (untracked) |
| `.dev/wip/c16b/inplace.py` | `acae88ea51b073deea71bd25f85afa2d9fc4ef30a43b93e6b9d6223430cf32c7` | Claude's revised guard.c mutant runner (untracked) |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` | Claude's mutant driver (untracked) |
| `.dev/wt16b2/src/upms/README.md` | `5a2ab9ea149ff5f18e8b6a46985382c38c62caf3f7943e81b381a86ebf7ff5a8` | Subject (changed) |
| `.dev/wt16b2/src/upms/archive.py` | `71a4c2eee6120bca99ca740a04d50451bb59095e53f758d3c847cf1044609067` | Subject (changed) |
| `.dev/wt16b2/src/upms/backup.py` | `35e938460443dc542be2bbca05ea453680c8e2530a2e7524a988e2c4b5f87b3a` | Subject (changed) |
| `.dev/wt16b2/src/upms/hostcheck.py` | `2702e18cd58b332bb6431167b8a17d4a92678baef555083143d5ec1a48147966` | Subject (changed) |
| `.dev/wt16b2/src/upms/replica_backup.py` | `e3ac42c0471f033a3f3d8c93f06cb11e58459979dea37d6c03d463b06364b167` | Subject (changed) |
| `.dev/wt16b2/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Subject (changed) |
| `.dev/wt16b2/src/upms/restore_command.py` | `ece4116daa4fba62bd292bf366e0ed0eb2f7b239c151974764bcf0d58ebae0c5` | Subject (changed) |
| `.dev/wt16b2/tests/README.md` | `218005a7c885787b93657a9c188f91a9cf4324f5aed4930634b3c2710395e13c` | Subject (changed) |
| `.dev/wt16b2/tests/review_mutants.py` | `3f34dcd9367255b060f0af2328e6d223c75c2a4a9253b09e663029d0979e9aba` | Subject (changed) |
| `.dev/wt16b2/tests/test_increment16b.py` | `9b4704e13aa05d3e8c1f28d326a0daf72652388961663e37d2d786cd0e6216d5` | Subject (changed) |
| `.dev/wt16b2/tests/test_increment16b_db.py` | `7ccaf99949796321e2a3bb27aa83d484092ee7c321fed1c1617effc89f5d0ebc` | Subject (changed) |
| `.dev/wt16b2/tools/egress/README.md` | `6e618e6bbfd2cba169ef91bbd3d2290ad71339376c69c8ab87359090b0d73310` | Subject (changed) |
| `.dev/wt16b2/tools/egress/guard.c` | `6733497b89888104941e6b94d607c95a128b7101d1ef9244254291e691cbb795` | Subject (changed) |
| `.dev/wt16b2/tools/hostcheck/README.md` | `e161e65201d3c4486f7c33b7fc30dec23d9a7ab40d0e4123d1cfa8b3a25adc52` | Subject (changed) |
| `.dev/wt16b2/tools/hostcheck/upms_hostcheck.py` | `efea55a61ead7821ec57c959d47816205445de2198b5dcbb2bfe6a561e42d6e2` | Subject (changed) |
| `.dev/wt16b2/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt16b2/src/upms/worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` | Context (unchanged in this round) |
| `.dev/wt16b2/src/upms/recovery_log.py` | `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4` | Context (unchanged in this round) |
| `.dev/wt16b2/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01.** Can a snapshot writer still write while the shared sample shows the allocation below the reserve? Is a stale sample refused?
2. **A02.** Can any child lose its collection owner on retirement or respawn? Is the disclosure kept?
3. **N1.** Can admission or startup still be refused merely because a walk is slow? Can a sample now be used when it is actually too old?
4. **N2.** Are the bounds right, without hiding a wedged supervisor?
5. **N3.** Can a descendant still hide an attempt?
6. **A03.** Is the runner's attribution now sound?
7. **Regression** in `archive`, `backup`, `replica_backup`, `restore_command`, `resources`, `hostcheck`, `tools/hostcheck` and `tools/egress`.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 16b Second Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 16b Second Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-two finding from both reviews;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 16b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
