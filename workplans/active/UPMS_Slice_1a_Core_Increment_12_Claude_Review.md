# UPMS Slice 1a-core Increment 12 Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). I am the independent reviewer named "(Claude)" in the request's §6. I am outside the author's family: the implementer is GPT-6.2 Sol (OpenAI).
- **Harness:** Claude Code, acting as a read-only subagent.
- **Date:** 23 November 2026.
- **Method:** independent implementation review under SSDP 7.2.1.
  - I rebuilt the requirements from D4 0.51, annex 6.28 R7, profile 0.60 §3.2, evidence 1.53 and D1 1.22 Definitions 16.8 and 16.9.
  - I then compared the code against them, using `git -C .dev/wt12 diff 1dd9fa6 e007ea3` and reading the files themselves.
  - I wrote no file, ran no test or program, and used read-only git only.

## 2. Files and hashes checked

Every hash below matches the request's table (SHA-256 computed by me). The worktree is at `e007ea3e458d45d468021c7dbd930ed6d49c6661` and is clean.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12.md` | `60af9c9097ada59dd7b75782d86e04a73ca595933d313478bde5e8434e238532` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s12/brief.md` | `8263b61419395f9c9d7a69da2592a1f8c4b5529ba84ca2b0f32f7655ae5671be` |
| `.dev/runs/s12/report.md` | `a2a2dea9f7dc0fd93553f0ac44ffcc6ef50d314db62f3f7e9b661e9e59ab29df` |
| `.dev/wt12/src/upms/README.md` | `86d7d0e388a3cf0e6656940b45640d94bc2ba47868a14731b2d83d7a3dddff4f` |
| `.dev/wt12/src/upms/authz.py` | `ec12cbc8840e6fb7d770f4ab032835d5fcc84bff19c4fdb707359bad905924e1` |
| `.dev/wt12/src/upms/capture.py` | `7ffad4379c04a14a5678e5b8f39f26ac3e1d264eedfe6564d6dd12935560e617` |
| `.dev/wt12/src/upms/checkpoint.py` | `ef110a791e15d422525e80f9611fddaa3939c1efccb7eeb9ec66f327c36fdd3a` |
| `.dev/wt12/src/upms/cli.py` | `63292d958525537147db84a613b44ccab9b6aa3b876c3e8e0b29b56b5b811a05` |
| `.dev/wt12/src/upms/config.py` | `2e453db44d24aa519bbb7b70f6f57557c7178196ad88a23234c78f5d73eea893` |
| `.dev/wt12/src/upms/daemon.py` | `bd1f8fcff40d7726595ded020348eed5119e84e291b64e2ef6719177f5883366` |
| `.dev/wt12/src/upms/db/migrate.py` | `878544d33c5f87b04e99fd58d5e565909bb032d77816418040bcd788b1986475` |
| `.dev/wt12/src/upms/db/migrations/0011_session_capture.sql` | `9369fd8b6a94d75ff9c9bad76d34bf473f6b641f3c110548f652945f89a7d6e2` |
| `.dev/wt12/src/upms/delivery.py` | `9d97924638f12e3dda2abda56ca6c7df1b86a459c04df3a47531b55a00b1dba7` |
| `.dev/wt12/src/upms/logged.py` | `5233f34f01ff4b41cd3cf9a6a13f450acc3015a22e0d4e141f1cdf5960d0383d` |
| `.dev/wt12/src/upms/mcp.py` | `0dae083a0c8f94019d743e3ff9e856df470b769d47f9d717021b462359a27280` |
| `.dev/wt12/src/upms/objectstore.py` | `dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855` |
| `.dev/wt12/src/upms/reads.py` | `91184b19f863847412e2db2d2440be231e930f180ba9045bbdca6b2c905002e4` |
| `.dev/wt12/src/upms/restore.py` | `07047d0b3ee17fc04f5aa1477b68554e4c2afe1c1450087b7d5223cc66979f68` |
| `.dev/wt12/tests/README.md` | `d1a85521241f8322aaeb385124693aa927c41c75dba73b7e14f0ef21aa886f94` |
| `.dev/wt12/tests/review_mutants.py` | `30abaa70f8c82b1b07acd533587ac1bf422930f0b7794bc28ec07e3e320a6fe6` |
| `.dev/wt12/tests/test_migrate.py` | `c366d7399348997517ced62fb357f7abade9b1a922ae3f4d8fda2b8518293fda` |
| `.dev/wt12/tests/test_session_capture.py` | `41c00de9c1e41b78b1fd0c358002bf9ae538c1b74de8dc1baa22a15e1c772760` |
| `.dev/wt12/tests/test_skeleton.py` | `13f1c3da4c42f3a9ea32b398324334c3f2b47580bd704d40329188c470d6dbb2` |
| `.dev/wt12/src/upms/release.py` (context) | `316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0` |
| `.dev/wt12/src/upms/committer.py` (context) | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| `.dev/wt12/src/upms/crypto.py` (context) | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `.dev/wt12/tests/base.py` (context) | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |

I also read the following, which are outside the package:

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (accepted D1, Definitions 16.8 and 16.9) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wt12/src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` |
| `.dev/wt12/src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` |
| `.dev/wt12/src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |

## 3. SERIOUS CHALLENGEs

### Sol's challenge 1: checkpoint expansion. Not a SERIOUS CHALLENGE; a reading and an interim limit.

D4 does not contradict itself here:
- §5.2 and §12.2 say what the canonical payload holds: a numeric `watermark_position`.
- §5.1 governs values that are visible to a client.
- §10.8 says `expand` at `full` returns the whole revision under current eligibility.

A checkpoint shown to a client can therefore carry its watermark as an opaque §5.1 token, or leave out the span UPMS generated for it. That is presentation, which D4 §23 delegates as "rendering layout". It is not a change to the contract.

Refusing `expand` on checkpoints (`reads.py:262-266`) is acceptable in increment 12 only as a stated limit, which I-106 records. Two notes:
- **The error code is wrong.** `unsupported_in_slice` is reserved by §5.3 and §18 for a later slice's kind. A checkpoint is this slice's own record, so the refusal should not be read as conformance.
- **Owner: increments 11 and 13.** The generated span `,"watermark_position":N}` (`capture.py:598-600`, `checkpoint.py:59-60`) is a span of the event and goes to E1 through the `event_committed` outbox. A search excerpt (increment 11) or a `get_context` projection (increment 13) could show the raw number. Both increments must keep that span out of rendered text, or replace it with a token.

### Sol's challenge 2: recovery from the newest backup. Sustained as SC-I12C-01, routed to D4. It does not block increment 12.

**The tension.** D4 §8.2 step 7 has start-up fetch a lost payload from "the mirror or the newest backup that holds it". But:
- §14.5 encrypts every archive to the recovery public key ("encrypted to the recovery public key", step 5).
- §14.4 and §14.5 supply the private half only through the owner's kit, on an authorized restore.

So in archive mode, the pilot's bound mode (profile §3.5), an unattended start cannot read any backup. That is true of the local target too. The backup branch of step 7, and evidence X26's "start-up recovery from a backup when the mirror lacks the object", cannot be realized as written without a change to key custody.

**What D4 should state.** One of two things:
- (a) The backup branch runs as an owner-authorized repair that supplies the kit. Start-up keeps listing `payload_unavailable` until that repair runs.
- (b) A payload backup that start-up can read, with its custody stated.

**Why it does not block.** That branch is not in increment 12's scope; the mirror branch belongs to increment 15. Increment 12's behavior (complete the local staged rename, otherwise list `payload_unavailable`) is the right interim behavior.

### Challenges of my own

I raise no further SERIOUS CHALLENGE. Two readings for D3 or D4 are in §5.

## 4. Findings

### F-I12C-01. Blocking, medium. Captured user and tool turns are treated as agent turns for declarations.

**Locations:**
- `.dev/wt12/src/upms/capture.py:643-644` sets `"missing" if source.turn_role is not None`.
- `capture.py:371-383` has no role gate on `declarations`.
- `.dev/wt12/src/upms/daemon.py:298-301` is the status counter.
- `.dev/wt12/tests/test_session_capture.py:260` and `:282` assert `before + 3`.
- README reading I-108.

**Authority:**
- Annex R7.2: the integration defect concerns "captured agent turns", and "For people, declarations are optional in both cases".
- D1 1.22 Definition 16.9: "Agent principals make declarations with their writes (D-107); people may", and "nobody can make a declaration for another speaker's span".
- D4 §8.1's `capture_turn` row cites R7.2 case 2 and must be read with it.

**Counterexample.** The adapter is configured, as in the `Turns` fixture.
1. `capture_turn{role: "user", text: "hi"}` with no declarations commits with `declarations_state = 'missing'`, and `upms status` `integration_defects.missing_declarations` rises by 1. A `role: "tool"` turn does the same. The test asserts +3 for one user turn, one tool turn and one agent turn. Any qualification share computed from this counter over-counts by every user and tool turn.
2. `capture_turn{role: "user", declarations: [{"kind": "referent", "referent_ref": X}]}` is accepted. The declaration is stored with the user's span and labeled as the speaker's, whose frame `speaker` is the owner, although the owner made no such statement.

**Bounded repair.**
- In `capture_turn`, user and tool turns take `declarations_state = 'not_required'`.
- Declarations on a user or tool turn are refused as a malformed adapter call, for example `capture_rejected{reason: "declaration_speaker"}`. This is not the forbidden refusal for missing declarations. Alternatively, D4 can rule that such declarations are dropped.
- Agent turns stay as they are.
- Change the test to `before + 1`, assert `not_required` on the user and tool turns, and add two `c12_` mutants: role-blind `missing`, and declarations accepted on a user turn.

### F-I12C-02. Blocking, medium. Direct-entry checkpoints get class A from an unobserved assertion.

**Locations:**
- `.dev/wt12/src/upms/cli.py:154` and `:190-196`: `--typed` maps to `input_mode="typed"` for JSON read from `sys.stdin`.
- `capture.py:332`: `"A" if input_mode == "typed"`.
- Tests at `test_session_capture.py:164-176`, and `:451-468`, which feeds an `io.StringIO` stdin together with `--typed`.
- Reading I-105.

**Authority:**
- D4 §8.1: `capture_direct` is "R for pasted or file input (`upms add --file`, or input arriving through a paste-detecting terminal path the client cannot distinguish: R) … unknown mode is R".
- D4 §2: direct entry is "observed with trustworthy span marking".
- The accepted reading I-72 in `cli.py:6-9`: "a command-line argument, a file and standard input cannot show whether the text was typed … Class A needs a prompt that tells typing from pasting, which is not built". Increment 12 overrides I-72 without saying so.

**Counterexample.** `upms save-checkpoint --typed < downloaded.json`, or `curl … | upms save-checkpoint --typed`. Every span and the record's `source_classes` become `["A"]` for file input that D4 classes R. This is the product's first path to class A, and it trusts an assertion that the CLI can disprove: stdin is not a terminal.

**Bounded repair.** Either:
- (a) Classify a direct-entry checkpoint as R always. Drop `--typed`, or refuse it, and record C-8.1-10 and X26's "A for the direct-entry checkpoint" as not realized until I-72's paste-detecting prompt exists. Or:
- (b) Put to the owner a reading that the owner's explicit attestation on an interactive terminal counts as trustworthy marking. Under (b), refuse `--typed` at least when `sys.stdin.isatty()` is false.

In either case, rewrite `c12_typed_checkpoint_relayed` and the CLI test to match.

### F-I12C-03. Non-blocking, medium; it must be owned. The daemon writes a different recovery log from the one restore and archives use.

**Locations:**
- `daemon.py:136-141` opens `Config.local_log` = `<data_dir>/log/local.log` (`config.py:95-96`).
- `restore.Places.log` = `<data_dir>/recovery.log` (`restore.py:111-112`).
- `restore.Places.log` is what `restore.instance` (`restore.py:338`) opens for the archive writer and replay, and what restore installs (`restore.py:287`).

**Counterexample.**
1. Through `upmsd`, the owner narrows session S's grant. The `session_grant` entry goes to `log/local.log` and the canonical row commits.
2. An archive built through `restore.instance` copies `recovery.log`, which has no such entry.
3. A restore given the surviving `recovery.log` replays nothing for S. A narrowing committed after the archive's cut is lost, so S gets `write_own` back. That is the loss §14.1 and §17 log narrowing to prevent.

The reverse also fails. After a library restore, `upmsd`'s `reload_restore_state` (`logged.py:135-151`) reads its own empty log. It discards the positions in `restore_record.unresolved_entries` (`p in entries` is false), so §14.2 (d) containment is not re-established.

**Why it does not block.** Backup and restore are not yet wired to `upmsd`, and the layouts already differed before this increment (keys at `kms.json` versus `scope_keys.json`). The test of GRANT-1's replay (`test_GRANT1_replay_recreates_a_decided_grant`) calls `apply_decided` in-process, so it does not show replay end to end.

**Bounded repair.** Give the instance one local-log path: make `Config.local_log` and `restore.Places.log` agree, or have the library take the path from the configuration. Add a test that a grant written through `upmsd` is in the log that `restore.instance` opens. Until then, list the limit in the README's not-yet list.

### F-I12C-04. Non-blocking, low to medium; owner: increment 13. Any string defeats the "claimed" label.

**Location:** `checkpoint.py:33-37` and `:84-86`. `evidence_refs` are free strings, and only an empty list gives `claimed_by`.

**Counterexample.** `confirmed_work: [{"text": "done", "evidence_refs": ["x"]}]` is shown as evidenced. The fixture itself uses `"r1"`, which is not a revision identity.

**Repair, at projection.** Show "claimed by ⟨author⟩" unless every reference names a revision the reader can read. The other option is to validate references at write time, the way declaration referents are validated.

### F-I12C-05. Non-blocking, low. The new log directory's entry is not made durable.

**Location:** `daemon.py:136`. `os.makedirs` creates `<data_dir>/log` without fsyncing `<data_dir>`. `FileLogCopy` (`recovery_log.py:218-232`) fsyncs only the directory the file is in. This departs from the codebase's own rule F-I6-02.

**Repair.** Fsync the parent after creating the directory, or create it at `upms init`.

### F-I12C-06. Non-blocking, low. `explain_access` through MCP records the target as released content.

**Location:** `daemon.py:563` passes `[target]` as released revisions, although the result carries no memory text.

**Effect.** The target's classes join the session's model-derived union (`capture.py` `released_classes`). For example, explaining access to an X record makes later notes carry X. This is conservative, but §13.1 gives such a result a size-only entry.

**Repair.** Release no revisions, or state this as a conservative reading.

### F-I12C-07. Non-blocking, low; a reading. User and tool turns get the exposure edge.

**Location:** `capture.py:686-688`.

**Effect.** §13.3 attaches the edge to writes from a session. A captured user turn is an observation, not a write derived from releases. Adding the edge is conservative; state it as a reading.

### F-I12C-08. Non-blocking, low; a limit. Start-up reads and hashes every payload.

**Location:** `capture.py` `recover_publishes` calls `make_durable` and then `_check_existing` on every committed, non-tombstoned event, at every start.

**Effect.** Start-up time grows with the total payload bytes. State this as a limit and measure it at qualification.

### F-I12C-09. Non-blocking, low; a limit. Archive rejection checks only the ZIP signature.

**Location:** `capture.py:121-122`.

**Effect.** A tar of text files is valid UTF-8 and is accepted, although §8.2 says "no archives". C-1 names only ZIP, so state this as a limit.

### F-I12C-10. Non-blocking, low; a reading gap. The grant shape and the grant-change gate.

**Locations:** `authz.py:129-130`, used by `require_scope` at `:270`.

**The grant shape.** `write_others` without `write_own` still gives scope-level `w`, so the session can still add records. D4 §4.4 puts "add records" with writes to the session's own records. The CLI test itself sets `--allow read write_others`.

**The gate.** The only thing that keeps grant changes away from MCP is the transmitter table (`daemon.py` `OPERATIONS`). `SessionGrant.authorize` (`logged.py:578-587`) authorizes the call as the owner without a session.

**Repair.** Derive scope-level `w` from `write_own` only, or record a reading. Optionally, pass the transmitter into the handler as a second check.

### Checked and found correct, within scope

**`save_checkpoint`:**
- Declarations are required from a session, with the explicit `none` form (X1).
- The class is M plus the release union at the commit position, with marks adding R or X.
- There is exactly one exposure edge.
- The payload is encrypted, and the task key is HMAC'd with no task text in clear.
- `watermark_position` equals the commit position.
- The latest checkpoint per task is found by commit position descending.
- C-1's size, never-store and quota checks run before staging.
- The size-only acknowledgement echoes nothing, and a retry replays.
- Staging inside the transaction is safe: the commit has no retry loop (`committer.py:466-526`), and a terminal refusal rolls back.

**`capture_turn`:**
- It cannot be reached with no binding: the greeting at `daemon.py:244-246`, the operation table, and the second check at `:368`.
- It cannot be reached through `cli` or `mcp`.
- Classes are R, M plus the union, and X.
- Frames are sealed, with unknown fields recorded as unknown.
- A repeated ingestion identity is one event.

**Recovery:**
- No acknowledgement precedes the rename, because the hook fires before `ensure_published` and the injected exception closes the connection.
- At start, staged renames complete before staged objects expire.
- The periodic sweep holds the commit lock and spares staged objects that a committed event references.
- Staging names carry the run identity.
- A lost payload reads `payload_unavailable` and is listed, never invented.
- An expired stage gives a non-terminal `payload_unavailable`, so the capture can be retried.

**Grants:**
- The default grant is as §4.4 states.
- `manage` is refused at admission, by the database check and in the effective rights.
- Revisions are append-only (REVOKE, tested) and written log-first.
- Narrowing a grant fences releases over the scope and waits for senders.
- `explain_access` names the grant.
- Authorization comes before the revision check (V-18, on the grant operation).
- A grant issued after review renews a contained session, as R-21 requires.

**Regression in the shared modules:**
- `_record_grant` keeps the earlier rule for other sessions' records.
- `require_scope` no longer adds `m`.
- The ZIP check and `_text_bytes` only tighten capture.
- Removing connection and peer identities from the logs makes them more content-free.

**The seven rebound anchors are faithful:** `i3_04`, `i3_05`, `c8a_transmitter_kind_unchecked`, `c8b_end_send_answers_twice`, `c10a_rendering_release_classes_dropped`, `c10a_rendering_echoed` and `c10a_rendering_cleartext_payload`. `c10a_rendering_echoed` now inserts the echo after accounting. It still shows its claim, because the envelope that is sent carries the echo.

**Each `c12_` mutant I traced would show its stated claim if killed**, except the two tied to F-01 and F-02:
- `c12_turn_missing_state_lost` and the T150 test fix today's role-blind behavior.
- `c12_typed_checkpoint_relayed` fixes the unobserved A.

**Fixtures.** C-2's crash points are injected exceptions, not process kills. The README states this, and it is acceptable for realizing the branches.

## 5. Disposition of the new readings and of the scoping

**Readings:**
- **I-105:** accepted, except the `--typed` gives A part, which is rejected (F-02).
- **I-106:** accepted as an interim limit. See challenge 1: change the error code, and keep the generated span out of rendered text.
- **I-107:** accepted.
- **I-108:** rejected as written: "stores `missing` for any captured role". It followed the brief, not R7.2 or D1 16.9 (F-01). The rest is accepted.
- **I-109:** accepted, with limits F-08 and F-09 and SC-I12C-01.
- **I-110:** accepted, but its log-replay claim is in-process only (F-03), with the F-10 note.
- **I-111:** accepted, with F-06.

**Readings for D3 or D4, not serious:**
- **The `capture_turn` row.** D4 §8.1 should be explicit that `missing` and the defect count apply to agent turns, as R7.2 says.
- **Unreadable referents in captured turns.** Annex R7.2 says captured turns are "never refuse[d], so that no evidence is lost", and also that "A referent the writer may not read is refused". Read with §8.4, D4 §8.1 limits "never refused" to missing declarations, and the code follows D4: it refuses an unreadable referent on a captured turn. A ruling should say whether such a turn should instead be committed with that declaration dropped and marked.

**Scoping in the request's §1:**
- **Decision 1 is accepted.** `capture_turn` is built at the operation boundary and is off by default, which is faithful to D-141. No parser is built.
- **Decisions 2, 3 and 4 are accepted.** T64-sum's coordination branch goes to 13; GRANT-1's lifecycle branches go to 13 and 14; C-2's mirror branch goes to 15. Each follows the workplan's case columns. V-65 and the V-18 `correct` branch are correctly left for later.

## Decision

**NO-PASS for increment 12 within its stated scope.** It rests on two concrete counterexamples, both with bounded repairs:
- **F-I12C-01:** captured user and tool turns are recorded as `missing` and counted as integration defects, and they accept declarations their speaker never made.
- **F-I12C-02:** `upms save-checkpoint --typed` classes file or piped input as A, against D4 §8.1 and the accepted reading I-72.

Everything else is non-blocking. A delta review after the repair can be confined to:
- `capture.py`: the `capture_turn` role handling and the class choice at line 332;
- `cli.py`: `save-checkpoint`;
- the T150 test and the CLI test;
- two or three new mutants.

Any later PASS stays conditional on the full suite, the owner's-terminal Unix run, and every mutant being killed by its intended test.

## Closing answers

1. **Material findings:**
   - Blocking: F-I12C-01 and F-I12C-02.
   - Non-blocking, to be owned: F-I12C-03, the split recovery log.
   - Non-blocking limits and readings: F-I12C-04 to F-I12C-10.
   - Challenges: SC-I12C-01 is sustained and routed to D4 (Sol's challenge 2); Sol's challenge 1 is dispositioned as a reading and limit.
2. **Realized results:** none produced or run. I reviewed only Sol's reported results (`py_compile`, 54 offline tests, the anchor preflight) and the integrator's 36-test run, as the request reports them; I did not re-run them.
   - **Null envelope, examined:**
     - the full source and test diff `1dd9fa6..e007ea3`;
     - `checkpoint.py` and migration 11 in full;
     - `committer.commit`, `FileLogCopy`, `release.fence` and `wait_for_senders`, `restore.Places`, `restore.instance` and `restore.status`, object-store staging and expiry, and `bootstrap.DEFAULT_SESSION_GRANT`.
   - **Null envelope, not examined:**
     - the internals of `delivery.acknowledge` and `delivery.read`;
     - `sessions.group_of` and `release.releases_covered`;
     - `rendering.py`, the index workers, the mutant runner and the test harness beyond what the new tests call;
     - any execution: the anchors, the mutant kills, PostgreSQL behavior, and the 2,000-token tool bound under the pinned tokenizer.
3. **Variants:** no analysis, data or parameter variants were evaluated. For F-02 and for each challenge I considered two alternative repairs or readings, which I state above; none was chosen by looking at results.
4. **Recorded tensions against D1 and D2:**
   - **What I searched:**
     - D1 1.22 Definitions 16.8 and 16.9 for declarations. They support F-01; I found no tension recorded against them.
     - D4 §24 for the recorded R-4 tension (T150's operation), which this increment does not touch.
     - `history/SEMANTIC_EVOLUTION.md` and the active review records for the payload, backup and `typed` input-mode topics. I found nothing recorded beyond reading I-72 in `cli.py`, which supports F-02.
   - **D2:** no judgment here relies on D2, and I did not consult it.
   - **What I could not reach:** owner-decision records outside the package beyond those cited, Astra's parallel review, and any external issue tracker.
