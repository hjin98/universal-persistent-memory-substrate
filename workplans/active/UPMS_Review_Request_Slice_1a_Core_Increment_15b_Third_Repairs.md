# UPMS Review Request: Slice 1a-core Increment 15b, Third Repairs (Round Four)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the third-round repairs of increment 15b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md`.

## 1. What changed

**The round-three reviews:**
- **the independent Claude review:** PASS, with R3-1 to R3-3 Low;
- **Astra:** NO-PASS, on F-15BR3-A01, which is the same defect as R3-1. A side-effect result key retired after the first verified resynchronization stayed held indefinitely.

**The repairs.** Claude decided them under D-147 (`.dev/runs/s15br3/brief.md`), and Sol made them in `9866448`, which follows `314b758` in `.dev/wt15b`:
- **R3-1 / A01:** a key with no deletion-copy row is held only until verified resynchronization;
- **R3-2:** owner attestation exits a `physical_residual` on an unreachable or disabled secondary, and an empty `lost+found` is ignored;
- **R3-3:** secondary listing errors keep holds and let other custody decisions proceed;
- **I-168:** the scope criterion reads "no persistent database has ever had a replica enabled".

**A Unix failure at `314b758`.** `test_PURGE_M_removes_young_publication_residue_on_both_nodes` failed. Sol diagnosed it as a test defect: a single controller tick can pass `purged_live`. The test now waits for `complete`, and still asserts that the residue is gone.

Claude changed no code.

## 2. Results so far

- **At `314b758`:**
  - the full TCP suite: 721 tests, OK, 40 skipped;
  - the 13-module Unix run: 508 tests, 1 failure, the test fixed here.
- **At `9866448`:**
  - `test_migrate`, `test_replica`, `test_deletion`, `test_keys`, `test_backup`, `test_archive_ops`, `test_restore` and `test_objectstore` gave 319 tests, OK, 32 skipped (TCP);
  - **running:** the 13-module Unix run;
  - **owed:** the `c15b_` mutants.
- **Conditions:** a PASS is **conditional on those runs and on every mutant being killed by its intended test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` | First-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Repairs.md` | `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284` | Second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Claude_Review.md` | `c57bf177b64ea351ee0e80717356f955f6784e04553c2887d40fb4a4d44434b6` | Second-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Repairs_Astra_Review.md` | `1615fb39221e5cc107ff1a12073345639b2290ce876b37fc84580855e0caf656` | Second-round Astra review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Second_Repairs.md` | `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77` | Third-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Claude_Review.md` | `d55d80afbb285d4d2fa13666a6d0cbec991ee4b186ac5f318a6579ccd82e2c6e` | Third-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Astra_Review.md` | `9b996976ddc43e489c9a242c5f6b3229835e629881c90b46c39c6e3e10203c6e` | Third-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 |
| `.dev/runs/s15br3/brief.md` | `e9a29a8c33a1c5d26499fa16433fbf20128201e9e00b6d0019987b6c8277d876` | Claude's third repair brief (untracked) |
| `.dev/runs/s15br3/report.md` | `5043fa1624db59e3d19c42b8d462a878ad9fbee286b69b03e4d9e2f6b34ee940` | Sol's third repair report (untracked) |
| `.dev/wt15b/src/upms/README.md` | `f87cae69661438a325c1050adea7512243cc8adff51c57ce6080ec2ba779af1a` | Subject (changed) |
| `.dev/wt15b/src/upms/deletion.py` | `2048e7ff6681652c10b79afc78512bfccdb1620c9adaf0b8dc58f2a647b0c285` | Subject (changed) |
| `.dev/wt15b/src/upms/keys.py` | `e35618977352b8071fe9310672a529eb57fcf993c2eeb93b42c7f1109db97356` | Subject (changed) |
| `.dev/wt15b/src/upms/replica_backup.py` | `404c478b172e7d847c53abd1389e2d8e1b3adedb54c8734cb46f639026afb4c9` | Subject (changed) |
| `.dev/wt15b/tests/README.md` | `a3a1b33a25e7cbd0e2ae3b9b4a05f4a6357c4066572ecb9f5679102760ae70fd` | Subject (changed) |
| `.dev/wt15b/tests/review_mutants.py` | `e2db299eaf389c62a84bbcf38ee40aed395d6420ea6c3e2d3596e645e425dbd8` | Subject (changed) |
| `.dev/wt15b/tests/test_replica.py` | `7d7534e8a237bf0dff0ce9cad552597740fc47433ecdd43723fc2f0270b8992f` | Subject (changed) |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in this round) |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` | Context (unchanged in this round) |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **R3-1 / A01.** Is the hold now released exactly when it may be, and kept while it must be? Do the inventory and the destruction still agree?
2. **R3-2.** Can a `physical_residual` be attested while its target is reachable and enabled? Is ignoring an empty `lost+found` safe?
3. **R3-3.** Can a listing error now record an exit, or hide a copy?
4. **The PURGE-M test change.** Is it a test defect, or does it hide a product fault?
5. **The new tests and mutants.**

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 15b Third Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 15b Third Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-three finding;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 15b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
