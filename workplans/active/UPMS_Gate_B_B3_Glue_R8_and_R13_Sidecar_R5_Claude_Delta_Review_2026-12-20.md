# UPMS Gate B: delta review of the B-3 glue amendment r8 and the R13 socket-sidecar amendment draft r5

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5 · **Independence** Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. I also wrote the r7 review that r8 answers, so this is a delta review by the same reviewer, not a fresh pair of eyes. · **Mode** Delta review under the software-design Independent Review contract.

R is the repository root. W is `R/.dev/wt16m`. The subject is commit `4889425` ("B-3 glue r8 and R13 r5") over parent `6865e90`. S is `R/.dev/wip/i16c/snap-b3r8`, an export of `4889425`.

**S against the commit.**
- I compared all 2,032 tracked files of `4889425` with S by SHA-256. All match. `src/upms/_hostcheck_tool.py` is a symlink in Git and in S, with the same target text.
- S also holds `__pycache__` files and a `upms-host-*` directory left by a suite run. Neither is tracked.
- All 54 rows of staging manifest r8 match. Repository files were checked against S and `.dev` files against R.
- The 15 rows of the B-0d r4 ratification match S.
- Codex's final snapshot index `final/r8.sha256` (482 files) matches S in `src`, `tests` and `tools`. Its copy `final/r8` equals S there, except for an empty sandbox residue folder `src/upms/.claude`.
- All 75 rows of `final/reported-logs.sha256` match.

**Writes.** I changed nothing in S or W and made no git writes. My only written file in R is this review. Test and mutant copies were under `$TMPDIR` only and are deleted. One disclosure: my first scratch folder name, `$TMPDIR/rv`, already held another session's files. I touched only my own files there, but I cannot rule out that an older `rv/base` or `rv/results.txt` from that session existed and was replaced.

## Verdicts

| Part | Verdict |
|---|---|
| B-3 glue r8 (amendment draft r8, staging manifest r8, report r8, code diff `6865e90..4889425` in `src` and `tests`) | **PASS.** All six F-R8 findings close in code and text. I rebuilt 11 of the 13 r7 survivors and ran them here: 10 are killed by the new tests, and N24 survives as an equivalent edit. The other two (N13, N14) need PostgreSQL. Codex's logs on the same source kill each at the targeted assertion, and the edits match mine. The scope rule held: r8 adds no product guard beyond what F-R8-02 and F-R8-03 need. 8 of my 10 fresh mutants of the r8 product changes are killed. Two survive: the `OSError` halves of the two initializer mappings that r8 touched (F-R9-01, Low). I found no wrong-result, containment, lock-ownership or key-custody defect. |
| R13 socket-sidecar amendment draft r5 | **PASS.** It only rebinds. It carries r4 by hash and binds B-3 r8, the r7 review and capacity r6 by their exact hashes. The option (a) rows stay held. |

**Readiness for owner ratification.** B-3 r8 plus R13 r5 is ready for owner ratification **only together with the owner's SC-R4-1 decision**, and only if that decision is option (a). This is the same condition as for r7. The ratification record must also:
- keep SC-R5-INIT as an open hold on every installed anchor and verifier start;
- state that the verifier restore route stays held. That route needs a successor revision with per-operation restore boundaries, and the F-R8-04 qualification of all three databases and `postgresql.auto.conf`;
- state that the 864-second anchor window, the 30-second stage deadline and the 32 MiB template ceiling are provisional fixture sizing;
- state that intake enforcement of the 192 MiB dump ceiling must exist before any installed anchor restore runs (see the F-R8-03 answer);
- carry F-R9-01.

If the owner chooses option (b), r8 is not ready.

**Counts.**
- Serious Challenges: two, both carried. Neither changed in r8.
- New findings: 0 High, 0 Medium, 1 Low (F-R9-01).
- Prior findings: all six F-R8 findings close.
- Mutants run by me: 21. Eleven are rebuilt r7 survivors (10 killed, 1 equivalent). Ten are fresh mutants of r8's product changes (8 killed, 2 survive). I also ran one signal control twice (F-R8-05).

## SERIOUS CHALLENGES carried

### SC-R4-1 · Anchor cluster and selection workdir. Held for the owner

**Route to:** the product owner, as owner of 0.42 §B3 and of the E24 key-free launch decision.

Unchanged. `_OPTION_A_OWNER_DECISION_SHA256 = None` (S `src/upms/gateb_recovery.py:140`). The installed inventory refuses `anchor-data`, `archive-selection` and `anchor-socket`. R13 r5 keeps the rows held. **Owner decision still needed.** My recommendation is unchanged: option (a).

### SC-R5-INIT · An installed `initdb` starts unattested host programs. Carried

**Route to:** the product owner as owner of 0.42 §B3.2, and the D4 E24 owner.

Unchanged in substance. r8 only maps failures of the runtime checks to their named refusals (F-R8-02). Installed initialization stays held because `initializer_fingerprints` defaults to empty. The PostgreSQL witness still reads the frozen fingerprint manifest (S `tests/test_gateb_b3_glue.py:2171`). The new unit tests use synthetic runtime files, so they no longer depend on the host's root owner. **Owner decision still needed** (route (i), (i′) or (ii)). My recommendation is unchanged: route (i) for the fixture and pilot, with the loader configuration added to installed qualification.

## New findings

### F-R9-01 · Low · The `OSError` halves of the two initializer mappings have no killing test

**Where.** S `src/upms/gateb_b3_workload.py:468` (empty search path) and `:493` (shell, loader and libc). r8 rewrote both `except` clauses.

**Evidence.**
- F02 removes `OSError` from the component mapping. F03 removes `OSError` from the empty-path mapping. Both survive the 154-test suite.
- No test makes a runtime file or the empty-path directory missing or unreadable. The new tests make only `ValueError` (untrusted parent, wrong digest, wrong mode) and `RuntimeError` (symlink loop).

**Consequence.** Fail-closed, with the wrong label. `initializer_path` runs inside `launch_inputs`, inside the native `create` call (`gateb_b3_glue.py:189`, `:230-240`). The B-0d launcher maps any `OSError` from `create` to `b0d_placement_unproved` (`gateb_b0d_launch.py:184-187`). That reason is in the helper's refusal set, so the channel survives and the launch latch is set. Without the mapping, a missing `/bin/sh` would read as a placement failure.

**Why Low.** No unsafe outcome is possible. The brief's scope rule asks for a killing test for every guard r8 touched. These two halves were there in r7 but sit on lines r8 rewrote.

**Repair.** Add a missing-shell case and a missing `empty-path` case. Each asserts its exact named refusal.

## Attack points

### 1. Does each F-R8 finding close?

**F-R8-01.** Closed.

I rebuilt 11 of the 13 r7 survivors on a copy of S and ran the review's suite: `tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`. That is 154 tests, with 7 PostgreSQL cases skipped. The unmutated baseline passes here without a uid shim.

| Mutant | Guard removed | Killed here by |
|---|---|---|
| N03 | server `statement_timeout` on the stage session | `test_verifier_stage_arms_server_deadline_before_create` |
| N04 | client deadline on the stage wait | `test_verifier_stage_client_deadline_cancels_pending_create`, `test_verifier_stage_refuses_late_success` |
| N05 | refusal of a stage that completes late | `test_verifier_stage_refuses_late_success` |
| N06 | 32 MiB `template0` ceiling | `test_verifier_stage_checks_template_ceiling_before_create` |
| N09 | shell interpreter names the pinned loader | `test_initializer_requires_pinned_shell_interpreter` |
| N10 | identity and ctime recheck | `test_initializer_rechecks_identity_and_ctime_after_hash` |
| N13 | payload reread checked at its call site | PostgreSQL only. Codex's `final/replay/N13.log`: `test_selected_payload_reread_refuses_before_opening_changed_bytes` fails because `open_sealed` was called on the changed payload. |
| N14 | log reread checked at its call site | PostgreSQL only. Codex's `final/replay/N14.log`: `test_selected_log_reread_refuses_before_parsing_changed_bytes` gets `log_chain` instead of `verification_failed` for `log/log.bin`. |
| N15 | `delivered` error mapping | `test_anchor_delivered_maps_position_error` |
| N16 | `resume` worker error mapping | `test_anchor_stream_maps_checkpoint_worker_error` |
| N24 | `or paused` in the drain loop | Survives. Equivalent (below). |
| N25 | `pg_wal` name filter | `test_anchor_wal_inventory_and_allocation_neighbors` |
| N26 | data-dump deadline before the final wait | `test_capture_refuses_expired_data_dump_before_final_wait` |

- **Edits.** Codex's `final/edits.json` spans for all 13 match the edits in my r7 appendix. I checked them text for text.
- **N13 and N14.** I read both tests. Each swaps the bytes that `open_part` returns after validation, on a copy of the selected archive. The payload test asserts that `open_sealed` never sees the changed payload. The log test asserts the `verification_failed` reason and that `_chain` is not called. Both target the call site, not the helper. Codex's E baseline on the same snapshot passes: 158 tests, OK, 0 skipped.
- **The other 6 the r7 review predicted (N01, N02, N08, N20, N21, N22).** Codex's E logs kill each at a PostgreSQL witness, as predicted. The 35 review mutants are all killed in Codex's E run on the final snapshot. I did not rerun those.

**N24 is equivalent.** I agree with Codex's argument, on the code (S `gateb_b3_helper.py:375-439`).
- `paused` becomes true only in the supply branch, right after `poll.unregister(supply)`.
- `supply` becomes `None` only in the supply branch, which needs a poll event on `supply`.
- While paused, `supply` is unregistered, so no such event can arrive. `poll` gives one tuple per descriptor, so the same poll result cannot hold a second `supply` event.
- So `paused` implies `supply is not None` at the loop test. Removing `or paused` changes no reachable outcome.

The new test `test_anchor_stream_waits_for_checkpoint_after_output_eof` covers the behaviour that matters: a pause that outlives output EOF still waits for the checkpoint.

**F-R8-02.** Closed. `_verify_initializer_file` now catches `(OSError, ValueError, RuntimeError)`. `Held` and `LockUnavailable` both subclass `ValueError`. The empty-path walk now has its own mapping.
- Mutant F01 drops `ValueError`. `test_initializer_maps_failed_component_trust_walk` kills it.
- Codex's X02 drops `RuntimeError`. The symlink-loop test kills it. In Python 3.12, `Path.resolve` raises `RuntimeError` on a loop.
- The wire test `test_initializer_trust_walk_refusal_keeps_helper_available` gets `b3_initializer_path_unproved` and then drains the helper. My F04 (no mapping), F05 (wrong reason) and F10 (reason taken out of `_REFUSALS`) are all killed by it.
- The test also expects `b0d_postlaunch_hold` from `require_healthy`. That latch is not new: `guarded` sets it before `create` runs (`gateb_b3_glue.py:146-149`). Every refusal in the final observation has always set it. The draft says so (r8 lines 58-60).
- Gap: F-R9-01.

**F-R8-03.** Closed. The code is `120 + 192 MiB // 8 MiB + (192 MiB // 8 MiB) × 30 = 864 s` (S `gateb_b3_helper.py:73-75`). The draft no longer claims endpoint coverage. The endpoints are outside the window:
- the baseline runs in `AnchorPace.__enter__` before the child starts;
- the end check runs after the child exits (`archive.py:1231-1241`).

The child's `slot` is the wire operation name (`gateb_b3_helper.py:675`, `Child(self, operation, …)`). So `child_output` in the anchor path really gets the 864-second window. F07, F08 and F09 are killed by the exact-value test for both operations. See also attack point 3.

**F-R8-04.** Closed in text. Draft r8 lines 157-165 say the predicate proves "no objects added" only, within the connected database and shared catalogs. It names what is outside the check: ACLs, comments, initial privileges, `template0` and `template1` contents, and `postgresql.auto.conf`. It says the predicate suffices only for the stage probe while restore is held. It requires the qualification before the hold lifts. No code changed, which matches the brief's preference.

**F-R8-05.** Closed. The stand-in now sets SIGINT to default before `signal.pause()` (S `tests/test_gateb_b3_glue.py:1782`). I ran the five stop fixtures from `sh` with `trap '' INT QUIT`:
- on S: 5 run, OK;
- with only the reset removed: all five fail.

This matches Codex's X05.

**F-R8-06.** Closed. Report r8's table uses one snapshot (`r8 / E` or `r8 / X`) for every row. The preliminary runs are named as lineage only. `final/replay/results.tsv` agrees with the table row for row.

### 2. The scope rule

r8 changes three things in `src`, all needed by a repair:
- the `stream_timeout` arithmetic (F-R8-03);
- the component `except` clause, now with `ValueError` and `RuntimeError` (F-R8-02);
- a new `try` around the empty-path walk (F-R8-02).

`RuntimeError` goes slightly past `LockUnavailable`. The brief allowed "any other non-`OSError` failure of the trust walk", and the symlink-loop test covers it. No other product guard was added.

My 10 fresh single-edit mutants of these changes:

| Mutant | Edit | Result |
|---|---|---|
| F01 | component mapping without `ValueError` | Killed: `test_initializer_maps_failed_component_trust_walk` |
| F02 | component mapping without `OSError` | **Survived** (F-R9-01) |
| F03 | empty-path mapping without `OSError` | **Survived** (F-R9-01) |
| F04 | empty-path mapping catches nothing | Killed: `test_initializer_trust_walk_refusal_keeps_helper_available` |
| F05 | empty-path mapping raises the shell reason | Killed: that test and `test_initializer_refuses_unpinned_runtime_and_nonempty_path` |
| F06 | component mapping always raises the shell reason | Killed: `test_initializer_refuses_unpinned_runtime_and_nonempty_path` |
| F07 | anchor `dump_bytes` 384 MiB | Killed: `test_anchor_restore_stream_windows_use_only_dump_bytes` |
| F08 | anchor window gets "+ 2" endpoint slots back | Killed: same test |
| F09 | window applies to `anchor-tenant` only | Killed: same test (canonical subtest) |
| F10 | `b3_initializer_path_unproved` removed from `_REFUSALS` | Killed: `test_initializer_trust_walk_refusal_keeps_helper_available` |

### 3. F-R8-03 arithmetic against capacity r6

**The arithmetic.** It is right. 192 MiB at 8 MiB/s is 24 seconds. 192 MiB in 8 MiB slices is 24 pauses. 24 × 30 s is 720 seconds. 120 + 24 + 720 = 864.

**Consistency with capacity r6.** It is consistent.
- The 192 MiB is capacity r6's proposed ceiling for both ordinary dumps combined (r6 line 133 and table line 138).
- The 8 MiB slice, the 30-second checkpoint and the 64 MiB WAL trigger follow r6's anchor section (lines 185-187).
- Capacity r6 sets no wall-clock limit on the anchor, so 864 seconds cannot conflict with it.
- Giving each restore the whole 192 MiB is a stated margin, because the split is not specified.
- The anchor phase is now bounded at about 2 × 864 s plus four endpoint checkpoints, about 31 minutes. Under r7 it was about 82 minutes.
- Extra pauses from the WAL trigger can use up the window. That refuses with the fence kept, which is fail-closed. It is an availability risk that only full-bound qualification can size. The draft says so.

**"The code still owes intake enforcement of the dump ceiling."** This gap does not matter while the current holds stand. It must close before they lift.
- **Why not now.** Three independent holds stop any installed anchor restore: installed E24 READER, the option (a) inventory rows, and the installed initializer under SC-R5-INIT. The fixture uses small synthetic dumps.
- **What bounds a larger dump today.** It is not refused at intake. The stream deadline bounds its time, which is fail-closed. The 288 MiB WAL hold bounds its WAL. The archive opener's existing decoded cap bounds its bytes.
- **When it starts to matter.** Ratifying SC-R4-1 (a) lifts only the inventory hold. Enforcement must exist before SC-R5-INIT or READER lifts. Otherwise the 864-second window and the anchor data line rest on a ceiling that nothing enforces.
- **What I recommend.** The ratification record should name this as a lift condition. That is why it appears under Readiness.

### 4. New defects; R13 r5

**New defects.** None beyond F-R9-01.
- `RuntimeError` also covers `RecursionError` and `NotImplementedError`. Mapping them to a named refusal is fail-closed.
- The new test fixtures replace `trusted_directory` and `os.fstat` only inside `gateb_b3_workload`, and only for the synthetic runtime root. The real-host fingerprint check is still exercised by the PostgreSQL witness.
- The v5 oracle, key custody, locks and descendant handling are unchanged by r8.

**R13 r5.** It only rebinds and is consistent.
- It carries r4 (`ec09059e…`) and binds B-3 r8 (`fb6338c2…`), the r7 review (`4c8faa17…`) and capacity r6 (`185dffbd…`). All four match S.
- It keeps the option (a) rows held and the SC-R5-INIT hold. It adds nothing else.
- Its sentence "The direct binding of B-3 Rule 4 moves to r8" is accurate. Rule 4 in r8 is unchanged from r7.

### 5. Readiness

See Readiness above. B-3 r8 and R13 r5 are ready for owner ratification together with SC-R4-1 option (a), with these held: SC-R5-INIT, verifier restore and installed READER. F-R9-01 is Low and can be carried to the next revision.

**The integrating session's 15-module suite.** It finished on S while I was writing this review.
- The log is `R/.dev/logs/b3r8-snap-suite.log`, SHA-256 `74a4ffe8…`.
- Its first line is `snapshot 4889425`. It records 553 run, OK, 4 skipped and zero real-host probes.
- The `.DONE` file says `exit=0`.
- That is 16 more tests than the r7 run (537).

Codex's own 15-module run was stopped part-way, as its report says. The integrating session's run fills that gap.

## Closure of prior items (the r7 review)

| Item | State | Evidence |
|---|---|---|
| SC-R4-1 | **Held for the owner** | `gateb_recovery.py:140`; R13 r5. |
| SC-R5-INIT | **Held for the owner** | Installed fingerprints empty; frozen manifest read by the PostgreSQL witness. |
| F-R8-01 | **Closed** | 10 of 11 rebuilt survivors killed here; N13 and N14 killed in Codex's PostgreSQL logs; N24 equivalent. Codex kills all 35 review mutants and 26 of 27 fresh ones on one snapshot. |
| F-R8-02 | **Closed, with residual** | `ValueError` and `RuntimeError` mapped and tested; wire refusal and drain tested. `OSError` halves untested: F-R9-01. |
| F-R8-03 | **Closed** | 864 s per restore; endpoints outside the window; exact-value test. |
| F-R8-04 | **Closed in text** | Draft r8 lines 157-165. |
| F-R8-05 | **Closed** | My ignored-SIGINT run: pass on S; all five fail without the reset. |
| F-R8-06 | **Closed** | One snapshot per row; preliminary runs as lineage. |

## Evidence

**Executed by me.**
1. SHA-256 comparison of all 2,032 tracked files of `4889425` with S.
2. Hash checks:
   - the 54 rows of staging manifest r8;
   - the 15 rows of the B-0d r4 ratification;
   - Codex's 482-row snapshot index;
   - the 75-row reported-log index;
   - the four R13 r5 inputs.
3. A full read of the diff `6865e90..4889425` in `src` and `tests`, all four r8 documents and the brief. Reads of `child_output`, `stream_timeout`, `_call`, the initializer functions, `trusted_directory`, B-0d `launch`, B-3 `launch`/`start` and the anchor restore loop in `archive.py`.
4. The baseline run described above (154 tests, OK, 7 skipped).
5. 21 single-edit mutants, four at a time.
6. The five stop fixtures under an ignored SIGINT, on S and with the reset removed.
7. An attempt to run the two new `test_upgrade_source` cases. PostgreSQL cannot create its Unix socket in my sandbox, which is expected and not a finding.

**Reused, not rerun.**
- Codex's E baseline (158 tests, OK, 0 skipped), its 62 E replays and its five X controls. All are on the snapshot that equals S.
- The integrating session's 15-module run on S: 553 run, OK, 4 skipped, `exit=0`.

**Missing.**
- Any PostgreSQL run of my own.
- An installed E24 path, a real cgroup, cross-UID behaviour, the native birth library, the owner tool, and anything at the admitted size.

## Bound inputs

| File (relative to S unless marked R) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r8_2026-12-20.md` | `79b83798b6e0a05f6167587d546f788de6097986026c5129b43d87776b99cbb0` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r8_2026-12-20.md` | `692d5e588514b6cb6ba47443c15835f2d55eb6818c3ec3312552a63add4524e2` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r5_2026-12-20.md` | `03a9a8ab608f5a32ddf814e6ebbef0a75fae0c6cf429f77f79820a46e0899c22` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R7_and_R13_Sidecar_R4_Claude_Review_2026-12-20.md` | `4c8faa1726143b004d29808e070cddd3c5529d538db0c47ead8db3e082af3e59` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `src/upms/gateb_b3_helper.py` | `758bdf4a83c4f3fa19edf030b9bbf765c73f8d3fd475b6de2c718891e6905400` |
| `src/upms/gateb_b3_workload.py` | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| `tests/test_gateb_b3_glue.py` | `a1abc66b0cec3c7355e19b0a17b3485e95db63e8cff9a0cb524e1e5156deae1b` |
| `tests/test_upgrade_source.py` | `5f8632dfe2abbf4f7e15f2eb78947dc3d35837d00c0452612e7ead41b8af695d` |
| R: `.dev/runs/s16cb3k/brief.md` | `ed4403c006637ba56b35fd5287db0ea160b71486aed559a3628370ba6c19ed8a` |
| R: `.dev/logs/s16cb3k/final/edits.json` | `11faebde8ad0f0d4293c23a7290bf7ced5c3199bc0bfa6a77f100c1b0a171f57` |
| R: `.dev/logs/s16cb3k/final/replay/results.tsv` | `3569d07ce02521c0fb5ee12a702fedc7f41181ad7c2a0282d770af3e5fdf5d58` |
| R: `.dev/logs/s16cb3k/final/local/results.tsv` | `077252771f4ce8b63347f2a8705d1e27a7eabd6ddf952d3a3dc7573ecece304c` |
| R: `.dev/logs/s16cb3k/final/signal/results.tsv` | `68f86c38c9bb289fdc996cfdb66f4457d9628a725acb088558f9956a8f43947e` |
| R: `.dev/logs/s16cb3k/final/r8.sha256` | `787ccbbd2f02074e25da5a6c698d7521aaa1acb9870e59e41f8978f0b6d8ddc3` |
| R: `.dev/logs/s16cb3k/final/reported-logs.sha256` | `0631216185a9219ee12a025cd10d9e3351fdd1648ab7002cabf57de30a24c5d4` |
| R: `.dev/logs/b3r8-snap-suite.log` | `74a4ffe8a8308cc639ef10e4afd4ed13c4eca9e4760e7fd1fe1481932a23eb6c` |

## Required disclosures

**1. Material findings.**
- SC-R4-1 and SC-R5-INIT are carried and held for the owner.
- F-R9-01 (Low) is new.
- The dump-ceiling enforcement is a lift condition for the ratification record.
- I launched no agents.
- There are no scientific findings. The subject is launch, exclusion and capacity machinery, and the v5 oracle is unchanged.

**2. Realized results and gate evidence.** I ran and reviewed engineering fixture results: one baseline, 21 mutant runs, two signal runs, and reads of Codex's logs. This review informs an owner ratification decision. I prepared no gate evidence and recorded no acceptance.

Null envelope:
- **Examined:**
  - the r8 product changes;
  - the 13 r7 survivors;
  - the new tests' logic;
  - the anchor window against capacity r6;
  - the signal fixture;
  - all hash bindings;
  - R13 r5.
- **Not examined:**
  - any PostgreSQL run of my own;
  - the 35 review mutants (Codex's run only);
  - modules outside the four I ran (the integrating session's 553-test run covers them);
  - installed, cgroup and cross-UID behaviour;
  - anything at the admitted size.

The materiality basis is a change to launch authority, exclusion, a named refusal, a capacity bound or the capture oracle, under 0.42 §B3, the E24 decision, the B-0d r4 ratification and the proposed capacity r6.

**3. Variants.** I evaluated 21 single-edit mutants plus one unmutated baseline, and one signal control in two states.
- **Selection.** I chose all edits from the r7 appendix and the r8 diff before any run. There was no selection among variants after results.
- **Criterion.** Whether the existing suite fails.
- **Scope.** No held-out data.
- **Lineage.** The 11 rebuilt survivors repeat the r7 review's edits. Codex ran the same edits on the same snapshot.

## Appendix: mutant edits

Each mutant replaces exactly one unique text span in a fresh copy of S under `$TMPDIR`. The driver asserts that the span occurs once. Each copy runs `PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`. No harness or shim was needed. All paths are under `src/upms/`.

**Rebuilt r7 survivors.** N03, N04, N05, N06, N09, N10, N15, N16, N24, N25 and N26 use exactly the text in the r7 review's appendix. They are also identical to Codex's `final/edits.json`.

**Fresh mutants of r8's changes.**
- **`gateb_b3_workload.py`:**
  - F01: `except (OSError, ValueError, RuntimeError) as error:` becomes `except (OSError, RuntimeError) as error:`.
  - F02: the same clause becomes `except (ValueError, RuntimeError) as error:`.
  - F03: `except (OSError, ValueError) as error:` before `raise Held("b3_initializer_path_unproved")` becomes `except ValueError as error:`.
  - F04: the same clause becomes `except ZeroDivisionError as error:`.
  - F05: `raise Held("b3_initializer_path_unproved") from error` becomes `raise Held("b3_initializer_shell_unproved") from error`.
  - F06: `raise Held(reason) from error` becomes `raise Held("b3_initializer_shell_unproved") from error`.
- **`gateb_b3_helper.py`:**
  - F07: `dump_bytes = 192 * MIB` becomes `dump_bytes = 384 * MIB`.
  - F08: `(dump_bytes // ANCHOR_SLICE) * CHECKPOINT_SECONDS` becomes `(dump_bytes // ANCHOR_SLICE + 2) * CHECKPOINT_SECONDS`.
  - F09: `if operation in {"anchor-tenant", "anchor-canonical"}:` becomes `if operation == "anchor-tenant":`.
  - F10: `"b3_initializer_shell_unproved", "b3_initializer_path_unproved",` in `_REFUSALS` becomes `"b3_initializer_shell_unproved",`.

**Signal control** (test code). Delete `signal.signal(signal.SIGINT, signal.SIG_DFL)` in the HelperDeath stand-in. Run the five stop fixtures via `sh -c "trap '' INT QUIT; exec …"`, unmodified and with the edit.

**Results.**
- Killed: N03, N04, N05, N06, N09, N10, N15, N16, N25, N26, F01, F04, F05, F06, F07, F08, F09, F10.
- Survived: N24 (equivalent), F02 and F03 (F-R9-01).
- Signal control: 5 of 5 pass on S; 5 of 5 fail with the edit.
