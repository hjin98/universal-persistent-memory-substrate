# UPMS Review Request: Slice 1a-core Increment 15b, the Replica's Branches

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 15b against D4 0.51, core 6.29, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.**

## 1. Scope

**Workplan increment 15** is "The replica contract under F-MODE `replica`". 15a built the replica's core and has both its second-round independent PASSes, conditional on its mutants (running).

**15b, this review, is the rest:**
- the payload mirror (§8.2's mirror branch; C-2's mirror recovery at start) and §12.7's mirror branch;
- the full `replica` protection row, shown only while every synchronized surface holds;
- physical backups matched and rotated under replica mode (§14.3, §14.5);
- the replica branches of:
  - PURGE-M and D2-status;
  - BK-3 (ii) and (iii), BK-5 (r1) and (r2), and BK-6's remainder, including the healthy-replica negative control;
  - T84, V-4 and V-16;
- **L-6:** deletion status after a disable keeps the disabled secondary's surfaces listed.
- **15a's round-two follow-ups:**
  - N-1, recorded as a limit;
  - N-2 and F-15AR2-A01, wording;
  - N-3, a typed `log_conflict`;
  - a mutant on `configuration_pending`.

**Not here:**
- **The pilot binds archive mode (profile 0.60 §3.5).** The replica is built and tested on the test host's second cluster, and is not deployed. P-2, P-3 and P-10 stay unrun.
- **Increment 16:** restore over a live instance, durable continuity attestation and node and site loss beyond T13 (c).

Claude's brief is `.dev/runs/s15b/brief.md`. Under §4.1 no case closes here.

**Sol raises a possible SERIOUS CHALLENGE, SC-I15B-01.** Claude has not dispositioned it; please do. In Sol's words (README, after I-165):
> "I-150's recurring-copy problem also applies to physical backups. While a wrapped unit key waits for all holding backups to rotate, subsequent physical bases or WAL can preserve its wrapped bytes. The implementation conservatively keeps those holds."

It is the physical-backup form of SC-I14AR-C01, which is with the owner (Owner Questions 11, question 9).

## 2. Who wrote what, and the commits

**Implementation.** GPT-6.2 Sol (OpenAI family, Codex) wrote it in `.dev/wt15b`, branch `upms-increment-15b`, from `6a8e975` (15a). **The subject is `6a8e975..83fef98`:**
- `4cb0fd8`: the build;
- `83fef98`: Sol's fix of one test defect from Claude's TCP run. A budget test assumed a `get_context` page spends fewer than a fixed 862 units, and an exact fit is legal.

**Carried forward from 14a's verification.** The tip `613b793` also holds three cherry-picked commits. They change tests only; no product code.
- `2988e15`, `cf25171` and `613b793` are the 12-to-14a mutant record.
- They add stronger tests for five mutants that had survived.
- They fix `test_lifecycle.SocketBarrier`'s skip condition. It required `os.pidfd_open`, absent from this host's Python, although the product uses `SO_PEERPIDFD`, so T02 (c) and (d) had never run here.

Review them only as context, or for any conflict with 15b.

**Claude's changes.** No product code. Claude resolved one cherry-pick conflict in `tests/test_overview.py` by keeping 14a's stronger paging assertions.

**Reviewers:**
- **This review (independent):** a Claude reviewer.
- **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt15b/`, at `613b793`.

**Reported results:**
- **At `4cb0fd8`, over TCP:** `test_replica`, `test_deletion`, `test_keys`, `test_backup`, `test_archive_ops`, `test_session_capture`, `test_lifecycle`, `test_migrate`, `test_restore` and `test_overview` gave 390 tests with 1 failure, the budget test fixed in `83fef98`.
- **At `4cb0fd8`, over Unix sockets:** `test_replica`, `test_recovery_log`, `test_daemon`, `test_skeleton`, `test_archive_ops`, `test_backup`, `test_deletion` and `test_session_capture` gave 343 tests, OK, 1 skipped.
- **At `83fef98`:** `test_overview` gave 43 tests, OK (TCP).
- **At `613b793`:** the full TCP suite and a 13-module Unix run, both running.
- **Sol's offline checks:** "678 mutant definitions, 0 invalid anchors"; 24 `c15b_` mutants, 9 of them killed offline.
- **Still owed:** the `c15b_` mutants.
- **Conditions:** a PASS is **conditional on the runs and on every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §8.2, §12.6, §12.7, §14.2 to §14.5, §15, §16, §18 to §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.5, §3.6) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 15 |
| `workplans/active/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` | Owner questions 11 (question 9: SC-I14AR-C01), not decisions |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Repairs_Claude_Review.md` | `1d3bcea988bd2237d76dfbbf98236cd52e39fb3d69fef7c25019233c9fa8beef` | 15a round-two independent review (N-1 to N-3) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Repairs_Astra_Review.md` | `9d4f31becf4d24aa045a6a3049904b1ef54c061d520637f1ac85eba7897e5152` | 15a round-two Astra review (F-15AR2-A01) |
| `.dev/runs/s15b/brief.md` | `5faa3243ad6a2a608c117cd947b23043e0090eb1b2a4f25ac33ca1193f213267` | Claude's brief to Sol (untracked) |
| `.dev/runs/s15b/report.md` | `ef7d0a3ede483b2f9b3e41d0739bd79c33c1eb8a61483a53ff6110a4db937442` | Sol's report (untracked) |
| `.dev/runs/s15bf1/brief.md` | `2e61069b0dea30c5d1f4a6083e969b00819187d317b23d995ada2fe2ed9d7e9b` | Claude's fix brief (untracked) |
| `.dev/runs/s15bf1/report.md` | `e874c4b2a16c939d4bbbb64f2ac4dd02437e956e82bb0506b50a613f6560f5d6` | Sol's fix report (untracked) |
| `.dev/wt15b/src/upms/README.md` | `893e7fa4ccfab3c54a9db5c527a0c63f5b0707cfea9e20edd0c88bc0797b1d3d` | Subject (changed) |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` | Subject (changed) |
| `.dev/wt15b/src/upms/archive_ops.py` | `d443745ee6f150f362d50cc8f116256701d26610116276137743c57254889f89` | Subject (changed) |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` | Subject (changed) |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` | Subject (changed) |
| `.dev/wt15b/src/upms/daemon.py` | `25c4dafe98f4c8a0f296b8be80e4249272818202c1b091cf753e35add38498c1` | Subject (changed) |
| `.dev/wt15b/src/upms/deletion.py` | `16564defbd2dc58b2a873fd499931df49906d538637cba7eb7fd95dfde80ac77` | Subject (changed) |
| `.dev/wt15b/src/upms/delivery.py` | `17b133892c3dc7f049989e509621275500b60fd29702ae72bb32eff210f36df8` | Subject (changed) |
| `.dev/wt15b/src/upms/disable_marker.py` | `9101c4456f18bb72a20f8f855077cadbe460eb1811480f9cf26a71d77d879998` | Subject (changed) |
| `.dev/wt15b/src/upms/keys.py` | `e2488b627dade1e7b6d2511681ac0d328592e6d5f810c873ee3e45b34f0e4f70` | Subject (changed) |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` | Subject (changed) |
| `.dev/wt15b/src/upms/mirror.py` | `9b71c424b341a93c5908db1c6ddcc994610fb5b23af507e935245eb27fd07626` | Subject (new) |
| `.dev/wt15b/src/upms/objectstore.py` | `34d60f9fbe5f34154069c7b7cedba9d33ec9b4e4f6841066693152b3f9fda30d` | Subject (changed) |
| `.dev/wt15b/src/upms/overview.py` | `fe818bea628d4b2022507f4baa25f409467419286e161b5de1dd4531831adce1` | Subject (changed) |
| `.dev/wt15b/src/upms/purge.py` | `0b369a30a9659ae70218ca4ae32796eb3f8f71ca517d993ca6f157494a760287` | Subject (changed) |
| `.dev/wt15b/src/upms/replica.py` | `88caf788105b38c58203a5aacadfe2935ffc94b3cd0f7c23e3a445630ac01b70` | Subject (changed) |
| `.dev/wt15b/src/upms/replica_backup.py` | `cc650f49e6f25b066e07c500c7de890fdb8194e268bdd63bb041db21f9ca3df1` | Subject (new) |
| `.dev/wt15b/src/upms/restore.py` | `26d288a9143696467bd4731d272c3cbd05dd3cd8b061d9e036f32715521943ba` | Subject (changed) |
| `.dev/wt15b/tests/README.md` | `134c3fc5831faf2f0a51235c9fd237d88d4a26f808df35627d1937004f7529f2` | Subject (changed) |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Subject (changed) |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` | Subject (changed) |
| `.dev/wt15b/tests/review_mutants.py` | `22122e3a313e0dbe3ff8239cabbd69f3283491cd6723e2498f92e76151f0b330` | Subject (changed) |
| `.dev/wt15b/tests/test_overview.py` | `406b5226aad16997cc6afbd6173e57ba5da872463f98d1a8037c8f27b54c8977` | Subject (changed) |
| `.dev/wt15b/tests/test_replica.py` | `7f27df5b94102f294306c527ec1233775e9b201d5ccda9da7c5bc3dec8bf1016` | Subject (changed) |
| `.dev/wt15b/tests/review_mutants_result_increment_10a_repair3.md` | `81df8e3664e5cb788cde4b42240bab3563054abffee43c9ab67f4b4fac5272cd` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/review_mutants_result_increment_10a_repair3_survivor.md` | `a0875ed48123e7d4fa3ec50715195c31501c877bbf18cc80b3cf0dc72ae1e122` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a.md` | `7c0981eaaf5540596356fceeb2746fffd0c3f50254429166551f685de5a58730` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_rerun.md` | `f722856f4fbbcf9c0d1cf87aba4d8f5e9c5927b6c47cb65715e2b1854d324158` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_unix.md` | `a9c53552b66eed9bf0011bdbf21108873fd2a7070528b26059cd1c7fc6c53f77` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_unix2.md` | `f31b9bca19f128917794d088741f7d914340d1ae15937f7238bfea47c3b64f2b` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/test_deletion.py` | `68a0c629b8bc8eeb1b48343cfc63d8b2c4ba5d0f0afa972a769989dc0d742029` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/test_index_e2.py` | `1c3ebd7f93275dac2c1f04286d8308c0a58264c6119a80e7f931c92fbd369e8e` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/test_lifecycle.py` | `143d91a778aa30cd6464af6373b81ceb73d6df436956b4f51230d89eb91ac214` | Carried forward from 14a (tests only) |
| `.dev/wt15b/tests/test_session_capture.py` | `214ac950cc17252e9d09fe7be092f1405af7c01550ddd35d5e06a7df6676309f` | Carried forward from 14a (tests only) |
| `.dev/wt15b/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` | Context (unchanged in 15b) |
| `.dev/wt15b/src/upms/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` | Context (unchanged in 15b) |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in 15b) |
| `.dev/wt15b/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` | Context (unchanged in 15b) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **The mirror (§8.2, C-2, V-29).** Can a capture be acknowledged before the mirror holds its payload, in replica mode? Does start-up recover from the mirror? Is a missing mirror object reported, never invented?
2. **Protection (core §12.7, D4 §14.5).** Is the `replica` row shown only while every synchronized surface holds, and withdrawn otherwise, in status, L0 and the manifest?
3. **Purge and custody (PURGE-M, D2-status, BK-5 (r1)/(r2), L-6).**
   - Does `purged_live` wait for every replica-side copy?
   - Do disabled copies stay listed until verified resynchronization or owner attestation?
4. **Physical backups (T84, V-16, BK-3).** Are bases, WAL, payload and key-inventory snapshots matched? Are they encrypted and rotated as specified?
5. **SC-I15B-01.** Is it a real defect in accepted authority, a design choice the implementation can make, or a limit? Is no erasure claimed while a copy may exist?
6. **15a's follow-ups.** Are they complete?
7. **The test fix in `83fef98`.** Is it a test defect, as Sol says, or does it hide a product change in L0 accounting? Sol could not say why the page now fits exactly.
8. **Tests and mutants.** Do they test what their case names claim?
9. **Regression** in the shared modules: `capture`, `lifecycle`, `objectstore`, `purge`, `deletion`, `keys`, `overview`, `restore`, `archive`, `backup` and `daemon`, with no replica bound (the pilot) as well as with one.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 15b Review (Claude)` or `# UPMS Slice 1a-core Increment 15b Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings (I-161 onward).

Then decide **PASS or NO-PASS for increment 15b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
