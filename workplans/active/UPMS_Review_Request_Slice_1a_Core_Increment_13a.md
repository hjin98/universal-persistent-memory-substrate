# UPMS Review Request: Slice 1a-core Increment 13a, Coordination, Checkpoint Continuation and the Overview

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 13a against D4 0.51, core 6.29, evidence 1.53 and the approved workplan, and decide as stated in §6.**

## 1. The split: why "13a"

Workplan increment 13 is "Coordination, checkpoints, overview, correction, suppression, redaction":
- **D4 scope:** §12.1 to §12.5, §7.1's correction state and barriers, §11 and §21.
- **Main cases:** DEC-1, COORD-1, T02, T36, T46, T56, OV2, OVL-1, SUPP-1, T04, HIST-1, T63 and I-2 (b).

**Claude split it for review under D-147**, as increments 8 and 10 were split:
- **13a, this review:**
  - coordination records (§12.1);
  - checkpoint continuation (§12.2, on increment 12's checkpoints);
  - the overview (§11);
  - the §21 surfaces those need.
- **13b, later:** correction state and barriers (§7.1), and correction, suppression and redaction (§12.3 to §12.5), with T02, OV2, SUPP-1, T04, HIST-1 and I-2 (b).

**Also deferred:**
- **to 10b:** the coordination key's embedding similarity criterion (V-23's fourth), since it needs the model;
- **to 11:** retrieval integration.

Claude's brief is `.dev/runs/s13a/brief.md`. Under §4.1 no case closes here.

**The base.** 13a is built on increment 12, which has both its second-round PASSes, conditional on its full suite, its Unix run and its mutants. Those runs are still pending.

## 2. Who wrote what

- **Implementation:** written by GPT-6.2 Sol (OpenAI family, Codex) in the worktree `.dev/wt13`, branch `upms-increment-13a`, commit `dfff846`, which follows `8a9f796`.
- **Integration:** Claude (Anthropic family) made two fixes after running the tests, both inside `dfff846`. Astra's review is from outside Claude's family, so it covers these lines.
  - **UTC times.** `coordination.py` and `overview.py` rendered stored times in the database session's local time zone, so a due date came back as `-06:00`. They now render UTC through a `_utc` helper (D4 §5.1). The failing test was `test_T55_V38_same_key_conflict_duplicate_cue_and_overdue`.
  - **A test bound.** `tests/test_session_capture.py`'s checkpoint continuation loop allowed 20 pages, and the continuation takes 20 or 21 pages as header sizes vary. It is widened to 40.

    This test is increment 12's. The same one-line fix is commit `6d2618a` on increment 12's branch, after both its reviews passed.
- **Reviewers:**
  - **This review (independent):** a Claude reviewer, outside Sol's family.
  - **Additional, not independent:** Astra (GPT-6, OpenAI family, Sol's family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt13/`.

**Reported results:**
- **Run so far:** `tests.test_coordination`, `tests.test_overview`, `tests.test_migrate` and `tests.test_session_capture` gave 76 tests, OK, 1 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:**
  - 13 offline tests;
  - an anchor preflight: "468 definitions, zero invalid anchors";
  - 8 offline mutants killed.
- **Still to run:** the full suite, the owner's-terminal Unix run and the `c13a_` mutants. They wait for the machine; one heavy run goes at a time.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

**Sol raised a possible SERIOUS CHALLENGE**, given here in its words. Claude has not dispositioned it; please do.
> "An exact `new` key request can disclose that an unreadable registry identifier exists. The offer withholds the key, but uniqueness refuses the identifier where an absent identifier would permit creation. D4 §§5.2, 7.2 and 12.1 need a decision on whether callers may test equality against restricted identifiers."

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §7, §8.1, §8.4, §10.8, §11, §12.1, §12.2, §13, §19 to §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§6.9, §10.2, §10.5, §12.1) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 13 |
| `workplans/active/UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` | Owner decisions, D-123 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Repairs_Claude_Review.md` | `9baeb7eca9019df55d9b5a0a49626e571ad4c8664c8fdca8e5334a31d3d6379b` | Increment 12's Claude PASS, F-I12C-R1 |
| `.dev/runs/s13a/brief.md` | `6a7ce2daaaa424f8c33426108eb73f71b07615fa2f89a4d1513e9207df2a2f22` | Claude's brief to Sol (untracked) |
| `.dev/runs/s13a/report.md` | `22034bcf1e616e0b8fef7b96878e77bf6db105f29987af53cba60fad8376ed0e` | Sol's report (untracked) |
| `.dev/wt13/src/upms/README.md` | `547c4ad8c8b12c7e9516e0e8b675c679be8ace7dbef1416eebffe3c714e3afc8` | Subject (changed) |
| `.dev/wt13/src/upms/authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` | Subject (changed) |
| `.dev/wt13/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` | Subject (changed) |
| `.dev/wt13/src/upms/checkpoint.py` | `e323ac0458af81e152aea207366fae0b8ec91ed5e81dfe8c229bd820e31072db` | Subject (changed) |
| `.dev/wt13/src/upms/cli.py` | `a5aede9282df14ac152d3872369cfa2110a0a56abc92e82cb6d3135c4e00bdb3` | Subject (changed) |
| `.dev/wt13/src/upms/coordination.py` | `0e40c320e61f042d125b9342993fa11ceb0b7ef7b56b83d8469ea6b19e60bb11` | Subject (new) |
| `.dev/wt13/src/upms/daemon.py` | `4fd0a1aa41bdf6f8bb652c41b0fd9b54f155172eb556bb77481f103ecac49ecf` | Subject (changed) |
| `.dev/wt13/src/upms/db/migrate.py` | `af527bb10559ce9fc52ca19130d5e7b83357bb28517095061e5680fc2ae2200d` | Subject (changed) |
| `.dev/wt13/src/upms/db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` | Subject (new) |
| `.dev/wt13/src/upms/delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` | Subject (changed) |
| `.dev/wt13/src/upms/index_jobs.py` | `9da19201ebd1a2d4393216689d731b4d31f44101f3dec905d3c40cd8506fce04` | Subject (changed) |
| `.dev/wt13/src/upms/mcp.py` | `5a4489a9cddde6d26886adb3c44204684a3bf22afe89dc8a7e0a0cf5ab037ce1` | Subject (changed) |
| `.dev/wt13/src/upms/overview.py` | `fffac0b0ad81be477c091f38ed2ac2e91d802934ab2cd66f9ff7aa70fd8f14c7` | Subject (new) |
| `.dev/wt13/src/upms/reads.py` | `4dfff0ea9de3ed76960e68c803a8598d4ad476b86f9daabe55396f3f7b9157c5` | Subject (changed) |
| `.dev/wt13/src/upms/release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` | Subject (changed) |
| `.dev/wt13/src/upms/rendering.py` | `d33f9c389b4c01df4518b94a2c80319caeaa37633728b847bf17d87899dbc3da` | Subject (changed) |
| `.dev/wt13/tests/README.md` | `a1e8a5fc8d6039734810cbfde68cf5d70f93a49a42a38411c4705b21f9bf023e` | Subject (changed) |
| `.dev/wt13/tests/review_mutants.py` | `3b4deb9d95c1dd6f2a2e6b1d965c0f782cf737c94a23d43e6f8069e1e376d3a7` | Subject (changed) |
| `.dev/wt13/tests/test_coordination.py` | `9de243f19da02285d0f113d30434463b5d988adf90ce3d36bdbdbf0a8612cc31` | Subject (new) |
| `.dev/wt13/tests/test_migrate.py` | `819f8421f39678a914fb5c71ca8017bd6b3ca6b6b60035219a1391d0facfa9fe` | Subject (changed) |
| `.dev/wt13/tests/test_overview.py` | `43066fa536ccb1b1a4d269d4f89f309296c7974ecb68d24c059039eb0705e566` | Subject (new) |
| `.dev/wt13/tests/test_session_capture.py` | `0cf12b1c2629f9f7e151c8a71f17caf399e97e4539beb3afcf8271a20620018f` | Subject (changed) |
| `.dev/wt13/tests/test_skeleton.py` | `e48b1eb360619742a13c4fc769f8a8b543b61c115268243403974f76a45d4e47` | Subject (changed) |
| `.dev/wt13/src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` | Context (unchanged) |
| `.dev/wt13/src/upms/outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` | Context (unchanged) |
| `.dev/wt13/src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` | Context (unchanged) |
| `.dev/wt13/tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Coordination (§12.1; DEC-1, X19 DEC-0, COORD-1, T55, W-6, X1, X30, V-21, V-22, V-38).**
   - Are the record kinds, their states and the decision status with D-123's labels as specified?
   - Are conflicts attributed?
   - Is a non-author's supersession recorded as a conflict, never applied?
   - Do the three lexical similarity criteria and `possible_duplicate_key` behave as stated, with near-miss negatives?
   - Are declarations required, and are classes, exposure, encryption, request identity and accounting as for the other writes?
2. **Checkpoint continuation (§12.2).**
   - Does continuation return the latest checkpoint plus the changes since its watermark?
   - Can the raw position reach a client?
   - Does `add_rendering` refuse a checkpoint (F-I12C-R1)?
3. **The overview (§11; T36, T46, T56, OVL-1, T63).**
   - Are hubs, lines, sources and tags as specified?
   - Is catch-up at read time within its scan budget, with stale marks?
   - Is overflow counted, and is `get_overview` released and accounted through §13?
4. **The hooks for 13b.** Is what 13b must add stated, with nothing claimed that is not built?
5. **Sol's challenge.**
6. **The tests and mutants.** Do they test what their case names claim? Would each `c13a_` mutant, if killed, show its claim?
7. **Regression** against increments 1 to 12, in particular in `capture.py`, `checkpoint.py`, `daemon.py`, `authz.py`, `mcp.py`, `reads.py`, `release.py`, `delivery.py`, `rendering.py` and `index_jobs.py`, and Claude's two fixes.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale, then compare the assembled code with it.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13a Review (Claude)` or `# UPMS Slice 1a-core Increment 13a Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of readings I-112 to I-120 and of the split.

Then decide **PASS or NO-PASS for increment 13a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
