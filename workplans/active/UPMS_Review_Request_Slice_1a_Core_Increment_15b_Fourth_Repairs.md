# UPMS Review Request: Slice 1a-core Increment 15b, Fourth Repairs (Round Five)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the fourth-round repairs of increment 15b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md`.

## 1. What changed

**The round-four reviews:**
- **the independent Claude review:** PASS. It raised R4-1 (Low; the physical repository is identified by path only) and noted three missing single-claim mutants.
- **Astra:** NO-PASS. Its blocker is F-15BR4-A01: a failed secondary scan could hide uncatalogued custody while destruction and completion proceeded. It also raised A02 (Low): the per-key inventory omitted a per-deletion residual attestation.

**The repairs.** Claude decided them under D-147 (`.dev/runs/s15br4/brief.md`), and Sol made them in `2802065`, which follows `9866448` in `.dev/wt15b`:
- **A01:** an incomplete scan records or keeps an unbounded `physical_residual` hold and keeps what it found. If the hold cannot be recorded, destruction and completion wait.
- **A02:** the per-key inventory shows the per-deletion attestation.
- **Mutants:** four single-claim mutants were added.
- **R4-1:** recorded as a transport-binding limit.

Claude changed no code.

## 2. Results so far

- **At `9866448`:** the 13-module Unix run gave 513 tests, OK, 1 skipped.
- **At `2802065`:**
  - `test_replica`, `test_deletion`, `test_keys`, `test_backup` and `test_migrate` gave 243 tests, OK, 33 skipped (TCP);
  - **running:** the Unix run;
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
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Third_Repairs.md` | `2a2a5b590d529f5a64c59d7012f3dc8061d0da97f422a7038082ba6c8bda8cac` | Fourth-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Claude_Review.md` | `7a76d2ca22e06dd7a224fd54466ae0dbc3681274ccc6615013f23ed27cbc6c84` | Fourth-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Astra_Review.md` | `c5f9e368f16ea7d31d6a784ebf075a741d03495ffe9c39ec8d97a124ecb509c2` | Fourth-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 |
| `.dev/runs/s15br4/brief.md` | `c6f3a74caef7acb3f1859286e24272da9b0bc162e4ec6df0e7d9dbf3c7b10fba` | Claude's fourth repair brief (untracked) |
| `.dev/runs/s15br4/report.md` | `fb47a375338d16948741fe512fcf580cd1105cb529cb014fe13fedca6b0994cb` | Sol's fourth repair report (untracked) |
| `.dev/wt15b/src/upms/README.md` | `90b9c8baa715d390bfafd75e2780cf3f9b4d088c93f7b5af2164e83973c07235` | Subject (changed) |
| `.dev/wt15b/src/upms/keys.py` | `689602f8c5c62063d9522dba06515680244435648396c13eb5b0d39458ae00b8` | Subject (changed) |
| `.dev/wt15b/src/upms/replica_backup.py` | `38738151d30ac5f0955ee9567d7aa492f5649ceadc87ad9817d2f837113d394b` | Subject (changed) |
| `.dev/wt15b/tests/README.md` | `c281566e7685880c2bf975916efe632d2da7185fea6577aef0a88bf552fc1b0c` | Subject (changed) |
| `.dev/wt15b/tests/review_mutants.py` | `d125b61f1d2bfc74191e9a1814dfe6c7b1c1d281100c29a1f2ca44bf576c05d8` | Subject (changed) |
| `.dev/wt15b/tests/test_replica.py` | `108780a1510f1a8af73f70bdf2977a3320eccb3bd739321141533b13f8797104` | Subject (changed) |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` | Context (unchanged in this round) |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in this round) |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` | Context (unchanged in this round) |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01.** Can any incomplete or failed secondary scan still let destruction or completion proceed without a conservative hold? Can the hold exit wrongly?
2. **A02.** Do the inventory, the deletion status and the destruction now agree for an attested residual?
3. **The new mutants.** Are they aimed at their claims?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 15b Fourth Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 15b Fourth Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-four finding;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 15b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
