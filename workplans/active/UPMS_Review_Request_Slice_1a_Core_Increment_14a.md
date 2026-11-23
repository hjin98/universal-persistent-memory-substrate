# UPMS Review Request: Slice 1a-core Increment 14a, Deletion, Purge and Key Destruction

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 14a against D4 0.51, core 6.29, evidence 1.53 and the approved workplan, and decide as stated in §6.**

## 1. The split: why "14a"

Workplan increment 14 is "Deletion, purge, key destruction, archive operations". Claude split it for review under D-147:

**14a, this review:**
- **D4 §12.6:** deletion with its preview and states;
- **D4 §12.7:** the purge scheduler, with purge debt in `upms status`;
- **D4 §15:** destruction of data, index, segment and hub key versions, with `complete_destructions` at start.

**Also:**
- the deletion branches earlier increments left: T02, OV2 and GRANT-1/V-65, T04's purge, and T55, T150 and CH-3;
- 13b's ingestion-identity obligation (I-131);
- 13a's deleted-key registry digest;
- P-9 on real segments, as a development check.

**Later:**
- **14b:** the archive operations (`upms backup reconcile` and scans, both `provider_held` exits, the triggers, the `upms-backup` process, a scope-key rotation command), with T84's archive branch;
- **15:** the replica branches;
- **16:** T04's old-backup restore.

Claude's brief is `.dev/runs/s14a/brief.md`. Under §4.1 no case closes here.

**The base:** 13b, then 13a, 12 and 10a. Each passed its independent review, conditional on its pending runs.

## 2. Who wrote what

- **Implementation:** written by GPT-6.2 Sol (OpenAI family, Codex) in the worktree `.dev/wt14`, branch `upms-increment-14a`, commit `f3f68d1`, which follows `07be746`.
- **Integration:** Claude changed no code. Claude's PostgreSQL run found three failures, which Sol fixed in one round (`.dev/runs/s14af/`):
  - two code defects: the recovery log rejected `attestation`, and `purge_backpressure` was missing from the error registry;
  - one test setup defect: a key-cache assumption.
- **Reviewers:**
  - **This review (independent):** a Claude reviewer.
  - **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt14/`.

**Reported results:**
- **Run so far:** `tests.test_deletion`, `test_lifecycle`, `test_index_e2`, `test_overview`, `test_coordination`, `test_migrate`, `test_skeleton`, `test_session_capture`, `test_capture` and `test_keys` gave 267 tests, OK, 5 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:**
  - 115 tests;
  - an anchor preflight: "580 definitions, 0 invalid anchors";
  - 30 `c14a_` mutants, of which 5 were killed offline.
- **P-9:** not run. Its real-segment fixture needs PostgreSQL at pilot scale.
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

**Sol raised a possible SERIOUS CHALLENGE**, given here in its words. Claude has not dispositioned it; please do.
> "Deletion confirmation can disclose a hidden dependency change. Under core §12.3, Annex R8, and D4 §12.6, adding an unreadable authored descendant can change the confirmation digest while leaving every visible preview row identical. The next confirmation returns `preview_changed`, revealing that an effect changed."

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §6, §7.1, §9.5, §9.6, §12.6, §12.7, §13, §14.1, §14.2, §15, §16, §18 to §21, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.3 to §12.6) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted retrieval annex 6.28 (R8) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 14 |
| `.dev/runs/s14a/brief.md` | `b3787994d1d1a54b5f4b1829dc17e8b0acc0c47f9ad1a9b404351f8cad2b8ad7` | Claude's brief to Sol (untracked) |
| `.dev/runs/s14a/report.md` | `2a7574c58e067c79df47a0bc53d48e883946b8926ae1b22ceb4bf9673465ebe1` | Sol's report (untracked) |
| `.dev/runs/s14af/brief.md` | `520b499925cb79dc8926fb4e49f15f4fc1af6e834d26bb459fa5bfd71e1b79a8` | Claude's fix brief (untracked) |
| `.dev/runs/s14af/report.md` | `218137284f782080741187fcfbbd2841371f10a8add1f4f3683ef3bf999936e6` | Sol's fix report (untracked) |
| `.dev/wt14/src/upms/README.md` | `4a835645a9627cb8d4f9d450795735a3a48bbb158e40d3b19872bd08807db0ac` | Subject (changed) |
| `.dev/wt14/src/upms/authz.py` | `87fea6bcede08513d8b3864c8e3a8c14b042232edc0239b5ff053a4cefa879cb` | Subject (changed) |
| `.dev/wt14/src/upms/capture.py` | `b375106d6bba3c242958c5e9c54c94f5aea81acf5865e4a6ac633f9c90042408` | Subject (changed) |
| `.dev/wt14/src/upms/checkpoint.py` | `100469ea600b17aa1903b07d74688883ca8922bf4b43b648bfc685ae616be0b7` | Subject (changed) |
| `.dev/wt14/src/upms/cli.py` | `40815b203772b9a65b0674f20027412fef622e9a8fbdc37c812bfd8337c060a3` | Subject (changed) |
| `.dev/wt14/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` | Subject (changed) |
| `.dev/wt14/src/upms/coordination.py` | `eda158e82278d83da59d7524cdbe8f0769454ed58e6a09c39270ce5ae166c5bd` | Subject (changed) |
| `.dev/wt14/src/upms/daemon.py` | `46109e5e30dcee0717007b7a92d419950ca38f348d01a19ba47279b8992d3c6d` | Subject (changed) |
| `.dev/wt14/src/upms/db/migrate.py` | `bb641f154fff470d18525da206988adc395e45fcfc5856666a19903bbcd8c6d5` | Subject (changed) |
| `.dev/wt14/src/upms/db/migrations/0016_deletion.sql` | `bb032948e9dca634d37f0d50f94af06f8c9c4cf9839ae743775a1545721d02ee` | Subject (new) |
| `.dev/wt14/src/upms/deletion.py` | `90610ae572c1629429fc227388aeb0b123295bb42566a2733f3fda3249a498be` | Subject (new) |
| `.dev/wt14/src/upms/delivery.py` | `12f693c56fadb0665cd553ee418a7cac99e09c3ba8fc65d82d17e3cb09e0a19c` | Subject (changed) |
| `.dev/wt14/src/upms/e2.py` | `5bed082e991018d0dc6d9b5ff88c33d4567fae7804ef4b85a307895f48946fac` | Subject (changed) |
| `.dev/wt14/src/upms/errors.py` | `a039b2539b2a638fa83f423368ec8710f48212060a0a965d142b349e4e5ec240` | Subject (changed) |
| `.dev/wt14/src/upms/history.py` | `feb1cf40bf608079e8382a7bacf25dcd144d973f27d9cd956a117ff4aabf1d90` | Subject (changed) |
| `.dev/wt14/src/upms/index_jobs.py` | `7ac82dabaef571ecedff95061d290ce2eebb8560b4cfd00862d4c6f093aef1a4` | Subject (changed) |
| `.dev/wt14/src/upms/keys.py` | `4477d879c1807673027d1a97b288fd2e1efada43db0d40c401bba4f95811a07c` | Subject (changed) |
| `.dev/wt14/src/upms/lifecycle.py` | `3ee8f5772a15ef02219c3e48ce4d13437577d69d8306771d0f9b8470025798bf` | Subject (changed) |
| `.dev/wt14/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` | Subject (changed) |
| `.dev/wt14/src/upms/mcp.py` | `b344c206069b22e8ba3817a2f1d9ba6e8d393dce1e17d2b158caedbdb56008ca` | Subject (changed) |
| `.dev/wt14/src/upms/objectstore.py` | `ba86791967090d5b612740da87ab2ec19b35c68ceee0b965de362a760efd4209` | Subject (changed) |
| `.dev/wt14/src/upms/overview.py` | `861e01de6c07a86b4d8405dafe5757073b60176c27d5c18343537c44b047d97b` | Subject (changed) |
| `.dev/wt14/src/upms/purge.py` | `aeffb15e9a48014448711a09a5d2db593b900913b7e82a4c56de4051cff61bc2` | Subject (new) |
| `.dev/wt14/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` | Subject (changed) |
| `.dev/wt14/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` | Subject (changed) |
| `.dev/wt14/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` | Subject (changed) |
| `.dev/wt14/src/upms/worker.py` | `7cd565fccd25332aa06d5c9a622e9e92125d13f2b2400f3c034959d618b6f7a6` | Subject (changed) |
| `.dev/wt14/tests/README.md` | `410a4d7ef56997cd2d9da570fe1be5d0c673fbdc9ef985a3f10dbf5155b59d99` | Subject (changed) |
| `.dev/wt14/tests/review_mutants.py` | `fba52c3f9f9c754d5f72f3ab3d0520ce753ac34bfca5b55e826b88a84c80fe69` | Subject (changed) |
| `.dev/wt14/tests/test_deletion.py` | `01999af5b7e801b357be841a78ceab37060874b5d09e9644903e19c38cdecae9` | Subject (new) |
| `.dev/wt14/tests/test_lifecycle.py` | `fb75d30c99374651489c84eb9798d521047c50fb1b872c67d13593b2524577a2` | Subject (changed) |
| `.dev/wt14/tests/test_migrate.py` | `fe7646ae8122b3027d7703a71417898c20182e74f0134f2552a937a10694b079` | Subject (changed) |
| `.dev/wt14/tests/test_skeleton.py` | `d91e6eee020391b0686511ae2d168cb56e3ab5117777f873db4bacf7b215b34f` | Subject (changed) |
| `.dev/wt14/src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` | Context (unchanged) |
| `.dev/wt14/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` | Context (unchanged) |
| `.dev/wt14/src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` | Context (unchanged) |
| `.dev/wt14/src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Deletion (§12.6; T153, BULK-1, GRANT-1/V-65, T02's delete branch).**
   - Are the preview, the confirmation and the states as specified?
   - Can a deletion be confirmed against a changed preview?
   - Can any held or committed release over a deleted item be sent after its barrier?
   - Is the status grant-checked?
2. **Purge (§12.7; T154, T155, T168, T03 (a), T04, OV2, CH-3).**
   - Is every copy removed: E1, E2, payloads, stages and the registry digest?
   - Is purge debt reported, with missed deadlines?
   - Can removed bytes be recaptured from a re-delivered source?
3. **Key destruction (§15; KMS-1, BK-1, BK-2, BK-4, BK-7, BK-8).**
   - Can a key version be destroyed while a live use, an archive pin or a known copy still needs it?
   - Does `complete_destructions` run at start?
   - Is the interim receipt during a KMS outage payload-free?
4. **Sol's challenge.**
5. **The tests and mutants.** Do they test what their case names claim? Would each `c14a_` mutant, if killed, show its claim?
6. **Regression** against increments 1 to 13b in the many changed shared modules.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 14a Review (Claude)` or `# UPMS Slice 1a-core Increment 14a Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings and of the split in §1.

Then decide **PASS or NO-PASS for increment 14a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
