# UPMS Review Request: Slice 1a-core Increment 15b, Second Repairs (Round Three)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the second-round repairs of increment 15b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md`.

## 1. What changed

**The round-two reviews:**
- **the independent Claude review:** PASS, with N-1 to N-3 Low;
- **Astra:** NO-PASS, on F-15BR2-A01 (physical WAL publication temporaries survive a verified-removal exit) and F-15BR2-A02 (an upgrade keeps a false completion and gives no verified-resynchronization exit for it).

**Claude's decisions (D-147), `.dev/runs/s15br2/brief.md`:**
- **A01:** repair.
- **A02:**
  - **The upgrade path from `613b793` is out of scope.** No database exists at that unreleased development commit; schema version 1 was corrected in place for the same reason. It is recorded as a reading.
  - **Its non-upgrade parts are repaired:** status never reports completion while any listed copy may exist, and resynchronization exits completed deletions too.
- **N-1:** status reports the effective `state`, the forward-only `recorded_state`, and `copies_may_exist`.
- **N-2 and N-3:** repaired.

**The repair commit.** Sol made the repairs in `314b758`, which follows `75a14a5` in `.dev/wt15b`. Migration 18 is amended in place; it has never been applied to a database. Claude changed no code.

## 2. Results so far

- **At `75a14a5`:** 376 TCP module tests, OK.
- **At `314b758`:**
  - `test_migrate`, `test_replica`, `test_deletion`, `test_keys`, `test_backup`, `test_archive_ops`, `test_lifecycle`, `test_restore`, `test_overview` and `test_objectstore` gave 381 tests, OK, 32 skipped (TCP);
  - **running:** the full TCP suite and the 13-module Unix run, which includes `SocketBarrier` and the replica host cases;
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
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 |
| `.dev/runs/s15br2/brief.md` | `643203d520021f8b183b88c01bc0e0ebf7b48e4f055ecf708f729427b4df1cdc` | Claude's second repair brief (untracked) |
| `.dev/runs/s15br2/report.md` | `f2903b18689ba1e2b4b4c0d99ede2ff2a872583c89ad8f670a82bbbe7b8db75d` | Sol's second repair report (untracked) |
| `.dev/wt15b/src/upms/README.md` | `a617679f07432fe741d8132c7f6a0ec37be0465809f5ded4b7b5d444307e5d60` | Subject (changed) |
| `.dev/wt15b/src/upms/db/migrations/0018_replica_resync.sql` | `164fa64c10e64d97b13dfc78413c4edaf40c544bce4237ade47aea7bd94245d6` | Subject (changed) |
| `.dev/wt15b/src/upms/deletion.py` | `7e1bfd0c12f3e10b87bfecd82967f58637fac5efeacd89e5e944688d8d2479b6` | Subject (changed) |
| `.dev/wt15b/src/upms/keys.py` | `c22b18886a03a814da4fb86c92b9bcf656bef33c3fcd4aa373bf2d5fc166eba2` | Subject (changed) |
| `.dev/wt15b/src/upms/purge.py` | `e58c9f497f3dd2096e2a5121bdb56025c9baedce1bea42f27fdd2bea7a17dbc1` | Subject (changed) |
| `.dev/wt15b/src/upms/replica.py` | `5ba38b5508dac98d43a66db23df6e520ed7ea3987ec23e911880a20f94b1772e` | Subject (changed) |
| `.dev/wt15b/src/upms/replica_backup.py` | `663be060058ba73e136764f56aa18fab68d5cf14f895b84731f239927119fae1` | Subject (changed) |
| `.dev/wt15b/tests/README.md` | `568df10a3fbd34a2b6062a2ce02ee6b375b18506c4f4004217a746168a77b1e8` | Subject (changed) |
| `.dev/wt15b/tests/review_mutants.py` | `8cff4fc37c41b4d83c35c9bb5a86efb445e4d8e87ff3e2754764ad08a63491f9` | Subject (changed) |
| `.dev/wt15b/tests/test_replica.py` | `13d26cf0500414095001d896b94eab12d789af2653f0a82dd6ad5e766a9692ad` | Subject (changed) |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in this round) |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` | Context (unchanged in this round) |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01.** Can any physical publication residue still exist while its artifact's custody is recorded as exited? Does an unrecognized entry hold conservatively?
2. **A02's in-scope parts and N-1.**
   - Can `deletion_status` show completion while a listed copy may exist?
   - Are `state`, `recorded_state` and `copies_may_exist` consistent?
   - Do consumers of the stored state still read the stored state?
3. **N-2 and N-3.** Do the key inventory and destruction agree? Is the mirror listing correct for early-purged units?
4. **The scope decision on the upgrade.** Is it sound? Is there any database the stated exclusion would wrongly cover?
5. **Tests and mutants.** Are the new tests and the seven new mutants aimed at their claims?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 15b Second Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 15b Second Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-two finding;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 15b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
