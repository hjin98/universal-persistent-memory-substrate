# UPMS Review Request: Slice 1a-core Increment 12, Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the second round of increment 12's two reviews, read-only

**Please review the repairs of increment 12 against your first review, and decide as stated in §4.** This is a delta review. The rest of the increment stands as your first review found it. The first-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12.md`.

## 1. What happened

**Both first reviews were NO-PASS:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_12_Claude_Review.md`:
  - F-I12C-01: speaker roles and declarations;
  - F-I12C-02: unobserved A;
  - F-I12C-03 to F-I12C-10, nonblocking;
  - SC-I12C-01: recovery from the newest backup.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_12_Astra_Review.md`:
  - F-I12-A01: checkpoint refusals and request identity;
  - F-I12-A02: start-up cleanup;
  - F-I12-A03: direct `explain-access` unreleased;
  - F-I12-A04: unobserved A;
  - F-I12-A05: checkpoint `expand` refused.

**The repairs.** Sol made them in its resumed session, from Claude's brief `.dev/runs/s12r1/brief.md`, whose §2 states each decision Claude made under D-147. In short:
1. **A01:** checkpoint logical arguments are bound under the request identity before validation, with a content-free retained refusal.
2. **A02:** start-up cleanup uses the runtime sweep's committed-reference protection.
3. **A03 and C-06:** direct `explain-access` commits a size-only accounting entry before handover and releases no revisions.
4. **C-02 and A04:** taken as option (a), keeping reading I-72. A direct-entry checkpoint is R, and `--typed` is refused. The A branch waits for I-72's paste-detecting prompt.
5. **C-01:** user and tool turns are `not_required` and refuse a supplied declarations field; only missing agent declarations count.
6. **A05 and C-04:** a checkpoint `expand`s at every detail level, with:
   - its structured fields;
   - its author attribution;
   - "claimed by ⟨author⟩" unless every evidence reference names a revision the reader can read;
   - its watermark only as an opaque §5.1 token.

   The raw position never reaches a client. Increments 11 and 13 must keep the generated span out of excerpts and projections too.
7. **C-03 and C-05:** the daemon and restore share one local log, `log/local.log`, and its parent is synced.
8. **C-10:** scope-level `w` derives from `write_own` only, and the grant handler checks the transmitter too.
9. **Readings and limits:**
   - C-07, C-08 and C-09;
   - the two `capture_turn` readings in the Claude review's §5;
   - SC-I12C-01, which goes to the owner. X26's backup branch has no workplan destination until the owner rules.

Sol's report is `.dev/runs/s12r1/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is the worktree `.dev/wt12`, branch `upms-increment-12`, commit `8a9f796`, which follows `e007ea3`. Every `src/` and `tests/` path below is under `.dev/wt12/`.

**Reported results:**
- **Run so far:** `tests.test_session_capture`, `tests.test_migrate` and `tests.test_daemon` gave 81 tests, OK, 5 skipped (Unix-domain socket tests), with PostgreSQL over TCP.
- **Sol's offline checks:**
  - 55 tests;
  - `py_compile`;
  - an anchor preflight: "406 mutant definitions, 0 invalid anchors", with 61 `c12_`.
- **Still to run:** the full suite, the owner's-terminal Unix run and the mutants. They wait for increment 10a's mutant run, so that two heavy runs never share the machine.
- **Conditions:** a PASS is **conditional on the full suite, the Unix run and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Accepted D1 1.22 (Definition 16.9) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12.md` | `60af9c9097ada59dd7b75782d86e04a73ca595933d313478bde5e8434e238532` | The first-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Claude_Review.md` | `3aa7ebcabd4d49241688bc866a96d2cd34685d4d592bda6ce65116ff7cc3c961` | Claude's first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Astra_Review.md` | `17656a37eceeea35068c81acf3cd1d66cc3af8bb04adcca1759283da35558105` | Astra's first review |
| `.dev/runs/s12r1/brief.md` | `351e4c39e0b723c1398da60803ec2ed5b437e67779b3aaf67607548af9a97e5a` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s12r1/report.md` | `f3f294cc5f9bb8e93ca7ee7cd6d9410719f07b4bdbfcdbd2dbd3e66b50ed632d` | Sol's report (untracked) |
| `.dev/wt12/src/upms/README.md` | `69f1f3b6ed2aec91f1dc1dab8cbbdbed415fa0107361e4ce36cc22711e4ed9b9` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/authz.py` | `a961f81a79fba9279c2152a0d53ce86208d8ed0480f87a280da58017cc860e1f` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/capture.py` | `7bd3c4521d280552039de477d8d986114c6accb0e8dc9b9de198795f51d6e3e5` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/checkpoint.py` | `1dd85aedbbfb4b80e701bf90a9152c6270df15382177431bd905465501a6782b` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/cli.py` | `ff71166dcfe36f67cf548f17303799c3fb9c3280a4b599f1ac5ff8d14a3fcfc9` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/config.py` | `4afdea79a588a763d3955aea0833eee9f120251ae109c32d8f074c616e182706` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/daemon.py` | `af9475948d336b3528fb5f9cf7a2e1f671567327972530cd58ae05ae481de112` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/delivery.py` | `513f8985627a57e52f60ad2e2509707509ba92fb7562aa454e4948d19faf763d` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/logged.py` | `3bf13fa46c42f50c8b0f48da1dd2477b6deee95c639df56b7a900f0d4df89979` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/reads.py` | `da06b1d0650943d5fee2aba4eaeb0edb3b925c3e3bcf5c9526d434499cae18d7` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/recovery_log.py` | `d2dcf0a110869c380f633c92351bcedc7d58d1543e36e629d85986af357cf493` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/restore.py` | `33ef592177c80f0b50022cc6f0f2cc50d87057ff84ab580ae55ceb055f734356` | Subject (changed in the repairs) |
| `.dev/wt12/tests/README.md` | `cbbc26cf39ae14d8802dde42db8644d8e7b034874c1acaabfb854e1a983dacdf` | Subject (changed in the repairs) |
| `.dev/wt12/tests/review_mutants.py` | `be84955f9789af6a21d6b54a0379bf12bed171497081d4da85e19ceed3c863f6` | Subject (changed in the repairs) |
| `.dev/wt12/tests/test_daemon.py` | `1f68fd0e1dbb2b112b3b8520dd97dfe4b674b55c6ce441270962a833d362e8cd` | Subject (changed in the repairs) |
| `.dev/wt12/tests/test_session_capture.py` | `12bd2d018c9cd93b7bf161503cd66d414d06c8efd8cb00a7240011ca83cebec7` | Subject (changed in the repairs) |
| `.dev/wt12/src/upms/db/migrations/0011_session_capture.sql` | `9369fd8b6a94d75ff9c9bad76d34bf473f6b641f3c110548f652945f89a7d6e2` | Context (unchanged since your first review) |
| `.dev/wt12/src/upms/mcp.py` | `0dae083a0c8f94019d743e3ff9e856df470b769d47f9d717021b462359a27280` | Context (unchanged since your first review) |
| `.dev/wt12/src/upms/objectstore.py` | `dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855` | Context (unchanged since your first review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each of your findings.** Is it repaired, with a test that would fail without the repair?
2. **Checkpoint `expand`.**
   - Can the raw watermark position reach a client through any layer or continuation?
   - Is "claimed" applied unless every reference is readable?
   - Is the read released and accounted through §13?
3. **Request identity.** Can a refused or a successful checkpoint under one request identity be followed by a different commit under it?
4. **The local log.** Is the path one path in every caller? Does replay of a grant work end to end?
5. **Regression** in the changed files.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 12 Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 12 Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your first review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 12 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
