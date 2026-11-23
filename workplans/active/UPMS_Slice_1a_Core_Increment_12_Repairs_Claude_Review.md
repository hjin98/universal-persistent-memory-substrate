# UPMS Slice 1a-core Increment 12 Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). I am the independent "(Claude)" reviewer, outside Sol's family.
- **Harness:** Claude Code, acting as a read-only subagent.
- **Date:** 23 November 2026.
- **Method:** delta review under SSDP 7.2.1.
  - I read `git -C .dev/wt12 diff e007ea3 8a9f796` for every changed file.
  - I re-read the surrounding code where a repair depends on it: `reads.expand` and `memory_result`, `rendering.Edit.authorize`, `committer.commit_bound` and `_commit`, `restore.instance` and its callers, and `delivery._size_only`.
  - I wrote nothing, ran no test or program, and used read-only git only.

## 2. Files and hashes checked

Every hash below matches the request's table (SHA-256 computed by me). HEAD is `8a9f796`, and `git status` is clean.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12_Repairs.md` | `5a23ebe05398e847de88b846787969aee9f42c0e1aa58098d02c200476d50a77` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12.md` | `60af9c9097ada59dd7b75782d86e04a73ca595933d313478bde5e8434e238532` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Claude_Review.md` | `3aa7ebcabd4d49241688bc866a96d2cd34685d4d592bda6ce65116ff7cc3c961` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Astra_Review.md` | `17656a37eceeea35068c81acf3cd1d66cc3af8bb04adcca1759283da35558105` |
| `.dev/runs/s12r1/brief.md` | `351e4c39e0b723c1398da60803ec2ed5b437e67779b3aaf67607548af9a97e5a` |
| `.dev/runs/s12r1/report.md` | `f3f294cc5f9bb8e93ca7ee7cd6d9410719f07b4bdbfcdbd2dbd3e66b50ed632d` |
| `.dev/wt12/src/upms/README.md` | `69f1f3b6ed2aec91f1dc1dab8cbbdbed415fa0107361e4ce36cc22711e4ed9b9` |
| `.dev/wt12/src/upms/authz.py` | `a961f81a79fba9279c2152a0d53ce86208d8ed0480f87a280da58017cc860e1f` |
| `.dev/wt12/src/upms/capture.py` | `7bd3c4521d280552039de477d8d986114c6accb0e8dc9b9de198795f51d6e3e5` |
| `.dev/wt12/src/upms/checkpoint.py` | `1dd85aedbbfb4b80e701bf90a9152c6270df15382177431bd905465501a6782b` |
| `.dev/wt12/src/upms/cli.py` | `ff71166dcfe36f67cf548f17303799c3fb9c3280a4b599f1ac5ff8d14a3fcfc9` |
| `.dev/wt12/src/upms/config.py` | `4afdea79a588a763d3955aea0833eee9f120251ae109c32d8f074c616e182706` |
| `.dev/wt12/src/upms/daemon.py` | `af9475948d336b3528fb5f9cf7a2e1f671567327972530cd58ae05ae481de112` |
| `.dev/wt12/src/upms/delivery.py` | `513f8985627a57e52f60ad2e2509707509ba92fb7562aa454e4948d19faf763d` |
| `.dev/wt12/src/upms/logged.py` | `3bf13fa46c42f50c8b0f48da1dd2477b6deee95c639df56b7a900f0d4df89979` |
| `.dev/wt12/src/upms/reads.py` | `da06b1d0650943d5fee2aba4eaeb0edb3b925c3e3bcf5c9526d434499cae18d7` |
| `.dev/wt12/src/upms/recovery_log.py` | `d2dcf0a110869c380f633c92351bcedc7d58d1543e36e629d85986af357cf493` |
| `.dev/wt12/src/upms/restore.py` | `33ef592177c80f0b50022cc6f0f2cc50d87057ff84ab580ae55ceb055f734356` |
| `.dev/wt12/tests/README.md` | `cbbc26cf39ae14d8802dde42db8644d8e7b034874c1acaabfb854e1a983dacdf` |
| `.dev/wt12/tests/review_mutants.py` | `be84955f9789af6a21d6b54a0379bf12bed171497081d4da85e19ceed3c863f6` |
| `.dev/wt12/tests/test_daemon.py` | `1f68fd0e1dbb2b112b3b8520dd97dfe4b674b55c6ce441270962a833d362e8cd` |
| `.dev/wt12/tests/test_session_capture.py` | `12bd2d018c9cd93b7bf161503cd66d414d06c8efd8cb00a7240011ca83cebec7` |
| `.dev/wt12/src/upms/db/migrations/0011_session_capture.sql` (context) | `9369fd8b6a94d75ff9c9bad76d34bf473f6b641f3c110548f652945f89a7d6e2` |
| `.dev/wt12/src/upms/mcp.py` (context) | `0dae083a0c8f94019d743e3ff9e856df470b769d47f9d717021b462359a27280` |
| `.dev/wt12/src/upms/objectstore.py` (context) | `dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855` |

I also read `.dev/wt12/src/upms/rendering.py`, which is unchanged in this round and outside the table.

## 3. SERIOUS CHALLENGEs

I raise none of my own.

SC-I12C-01, recovery from the newest backup, stays with the owner as routed. The README's not-yet list now states:
- that the encrypted archive needs the owner's recovery kit;
- that X26 and C-8.2-14 have no workplan destination until the owner rules.

This disposition is correct.

## 4. Disposition of my first-round findings

- **F-I12C-01. Repaired.**
  - What changed:
    - `capture.py:671` records `missing` only when `turn_role == "agent"`.
    - `daemon.py:380-381` refuses any `declarations` field on a user or tool turn with `capture_rejected{reason: "declaration_speaker"}`, before anything is stored.
    - The status count (`daemon.py:297-302`) now also requires class M, which is redundant but harmless.
  - Tests that fail without the repair:
    - the T150 test now asserts `before + 1` and `not_required` on the user and tool turns;
    - `test_T150_user_and_tool_declarations_are_malformed` covers the `none` form, `[]` and `null`, and checks that no event is written.
  - Mutants: `c12_turn_role_blind_missing` and `c12_user_turn_declarations_allowed`.
- **F-I12C-02. Repaired, as option (a), keeping I-72.**
  - What changed:
    - `capture.py:332` is `cls = "M" if agent else "R"`.
    - `--typed` is gone from the parser, so argparse exits 2.
    - The daemon refuses `input_mode` as `plan_invalid`, stored under the request identity.
  - Tests: they assert R for stdin, the `plan_invalid` refusal and the SystemExit.
  - Mutant: `c12_checkpoint_unobserved_A`.
  - C-8.1-10 is recorded as not realized until I-72's prompt exists.
- **F-I12C-03. Repaired for the log.**
  - What changed:
    - `config.local_log_path` (`config.py:57-58`) is the one path. `Config.local_log`, `restore.Places.log` (`restore.py:111-113`), `restore.begin` (`restore.py:288`), `restore.instance` (`restore.py:332-349`) and the daemon (`daemon.py:136`) all use it.
    - `FileLogCopy.open_local` (`recovery_log.py:218-237`) adopts an older `recovery.log` by hard link and then unlinks it. It refuses when two distinct logs exist. A crash between link and unlink is handled by the `samefile` check.
  - End-to-end replay through `restore.instance` and `restore.replay` on the real log is tested in `test_GRANT1_replay_recreates_a_decided_grant`.
  - **Remaining limit (pre-existing; not this finding).** `restore.instance` called without `cfg`, as in `restore.py:367`, still opens `scope_keys.json`, while the daemon opens `kms.json`. A restored data directory is therefore not yet servable by `upmsd`. Whole-archive restore stays integration evidence, as the tests README says.
- **F-I12C-04. Repaired.**
  - `checkpoint.attributed` (`checkpoint.py:69-79`) labels an entry claimed unless it has references and every one is an identity the reader can read.
  - The test covers five cases: no reference, a readable one, readable plus hidden, an absent identity, and a non-identity.
  - Mutant: `c12_checkpoint_claim_accepts_unreadable_refs`.
- **F-I12C-05. Repaired.** `open_local` fsyncs the parent after `makedirs` and again after the adoption. An offline test checks the first fsync's argument. Mutant: `c12_local_log_parent_unsynced`.
- **F-I12C-06. Repaired.**
  - `explain_access` is now a size-only acknowledgement (`daemon.py:552-556`) that releases no revisions.
  - The test checks the release row: kind `size_only`, `C_ref` 0, the envelope size, an empty released list, and the recipient's session.
  - The direct recipient is the owner with no session, separate from the inspected `--session`.
  - A failed accounting entry suppresses the output (`test_direct_explain_release_failure_emits_no_evaluation`).
- **F-I12C-07, F-I12C-08, F-I12C-09.** Recorded as a reading and limits in I-107 and I-109, as decided. Accepted.
- **F-I12C-10. Repaired.**
  - What changed:
    - `_grant_letters` derives scope-level `w` from `write_own` only.
    - `_record_grant` grants `w` on others' records only under `write_others`.
    - `SessionGrant.require_transmitter` (`logged.py:583-589`) checks independently that the transmitter is the tenant's `cli` service principal, both in `run` and in `authorize`.
  - Tests:
    - `test_GRANT1_scope_add_requires_write_own`;
    - `test_GRANT1_handler_rejects_mcp_despite_daemon_route`, which widens the daemon's route to show the handler refuses;
    - the W-5 test, which checks that `run` is never reached through MCP.
- **Request identity (Astra's A01), which the request asks me to falsify.**
  - How it works now:
    - A checkpoint's binding covers an unkeyed SHA-256 of the canonical arguments as sent. That digest is used only inside the keyed binding.
    - The binding is computed before any validation (`capture.py:439-444`).
    - A request whose identity is already stored goes straight to `commit_bound` with `_never_new` (`capture.py:488-489`).
  - I found no trajectory in which a refused or successful checkpoint is followed by a different commit under the same identity:
    - A stored terminal refusal makes a changed retry `idempotency_conflict`.
    - A stored success makes a changed retry that would have been refused `idempotency_conflict`.
    - A concurrent pair that both miss the pre-check meets `_commit`'s digest comparison under the commit lock.
    - Non-terminal errors are still not stored, as reading I-3 intends.

  Both trajectories are tested.

## 5. New findings

### F-I12C-R1. Low to medium; non-blocking; better stated as a limit (D-147). The raw watermark can still reach a client through a rendering.

**Location:**
- `.dev/wt12/src/upms/rendering.py:35-43`: `Edit.authorize` accepts any span of any `kind = 'event'` record, `task_checkpoint` included.
- `capture.py` `payload_spans`: the generated suffix is a canonical span.

**Counterexample.**
1. A session saves a checkpoint, revision C, with N authored spans. The generated span is number N.
2. It calls `upms_add_rendering{of_revision: C, of_span: N, edits: [{insert_at: 0, text: "x", basis: "speaker", link_ref: C}], declarations: [{"kind": "none"}]}`. Span numbers are small integers, so an agent can probe them.
3. `upms_expand{revision: <rendering>, detail: "full"}` goes down the generic path and returns text containing `,"watermark_position":<raw position>}`.

That is exactly what the repair claims never happens ("the raw position never reaches a client", D4 §5.1). A rendering of an authored checkpoint span also shows the raw JSON, without the "claimed by" labels.

**Bounded repair.**
- Refuse `add_rendering` whose `of_revision` is a `task_checkpoint` (`not_found_or_unauthorized` or a typed refusal). At minimum, refuse the generated span.
- Add a test and a `c12_` mutant.
- Add the rendering path to I-106's list next to increments 11 and 13.

This can be repaired now or by increment 13. It must be closed before increment 16.

### F-I12C-R2. Low; a reading. A checkpoint `expand` reports the `index` layer it does not serve.

**Location:** `reads.py:265`, `served_layer(detail, LAYERS if structured else SERVED)`. The test `test_checkpoint_expand_all_layers…` asserts `env["detail"] == "index"`.

**Counterexample.** `expand{revision: C, detail: "index"}` returns the whole structured projection, but the envelope says `detail: "index"`. D4 §10.8 gives `expand` no `index` layer and requires "the envelope states the layer served". `index` should therefore be answered as `excerpt`.

**Repair.** Map `index` to `excerpt` for checkpoints too, keeping the same projection, and change the test's expectation. Or record a reading that a checkpoint's layers coincide. Either way, do not report a layer that was not served.

### F-I12C-R3. Low; a reading. The `full` explanation drops the per-right reasons.

**Location:** `authz.py:316`, `result.pop("right_reasons")`.

**Effect.** The `index` layer shows `right_reasons`; `full` replaces them with the entry list, the selected grant and the top-level `reason`. §10.8's `full` is "the whole evaluation", so it would naturally be a superset of `index`. Nothing is lost that cannot be derived, and the change keeps the agent's envelope under its 256-token bound.

**Repair.** State this in I-111, or keep `right_reasons` when the envelope fits.

### Regression check

I found no regression in the changed files:
- The daemon helpers `_marks` and `_declarations` that were removed are fully replaced by `capture.parse_marks` and `capture.parse_declarations`, with the same checks; the surrogate check now goes through `canonical.dumps`.
- `save_note` and `add_rendering` keep their path.
- Start-up cleanup now uses `expire_uncommitted`, which holds the commit lock and protects referenced stages.
- The direct `explain_access` envelope is sized by `_fixed`, without the agent-facing cap.
- `test_daemon.py` follows the `cfg.key_store` path.

## 6. Disposition of the revised readings

- **I-105:** accepted.
- **I-106:** accepted, with F-I12C-R1, which adds the rendering path, and F-I12C-R2.
- **I-107:** accepted.
- **I-108:** accepted. It now follows annex R7.2 and D1 1.22 Definition 16.9, and records the §8.4 refusal of unreadable referents as a reading.
- **I-109:** accepted, with its limits.
- **I-110:** accepted, with the pre-existing key-path limit noted under F-I12C-03.
- **I-111:** accepted, with F-I12C-R3.

## Decision

**PASS for increment 12 within its stated scope**, conditional, as the request states, on:
- the full suite;
- the owner's-terminal Unix run;
- every mutant, including the 61 `c12_` mutants, being killed by its intended test.

**What I checked:**
- each of my ten first-round findings against its repair, its test and its mutant;
- every request-identity trajectory through `_capture` and `committer._commit`;
- every caller of the local-log path;
- the checkpoint `expand` projection, its pages, its continuation fingerprint, its opaque watermark and its release accounting;
- the `explain_access` accounting for both recipients;
- the grant-rights derivation and the second transmitter check;
- regression across the changed files.

F-I12C-R1 is stated as a limit to repair by increment 13, and in any case before increment 16. F-I12C-R2 and F-I12C-R3 are readings.

## Closing answers

1. **Material findings:** none blocking. There are three new non-blocking findings: F-I12C-R1, a limit to be repaired; F-I12C-R2 and F-I12C-R3, readings.
2. **Realized results:** none produced or run. I took the reported results (81 tests OK with 5 skipped; Sol's 55 offline tests; the preflight, 406 definitions with 0 invalid anchors) as reported, without re-running them.
   - **Null envelope, examined:** the full `e007ea3..8a9f796` diff, plus the `reads.expand`, `memory_result`, `rendering.Edit.authorize`, committer and `restore.instance` code it relies on.
   - **Null envelope, not examined:**
     - the internals of `tokens.issue` and `tokens.verify`;
     - `delivery.read` and `envelope_only`;
     - the mutant runner;
     - the test harness beyond what the new tests call;
     - any execution: mutant kills, PostgreSQL behavior, the size of the 256-token envelope under the pinned tokenizer.
3. **Variants:** none evaluated. For each of F-I12C-R1 and F-I12C-R2, I gave two alternative repairs; neither was chosen from results.
4. **Recorded tensions:** I relied on D1 1.22 Definition 16.9 for the declaration-speaker repair, and re-checked its text ("people may"; "nobody can make a declaration for another speaker's span"). I found no tension recorded against it in the active review records or in `history/SEMANTIC_EVOLUTION.md`, as searched in round one; I did no new search this round. No judgment here relies on D2. I could not reach owner records beyond the package, or Astra's round-two review.
