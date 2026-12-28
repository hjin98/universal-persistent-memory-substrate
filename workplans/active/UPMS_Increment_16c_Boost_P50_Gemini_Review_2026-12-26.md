# Review of piece P50 (Amendment 17: a restore that a fault interrupts)

**Verdict: NO-PASS** (4 `must` findings: `F-GP50-01` to `F-GP50-04`).

Reviewed by Gemini Helium (outside reviewer) against Amendment 17 draft 9 (D-229) and the merged F86 export. No other agents were started.

---

## Summary by brief question

1. **Both faults and step 3 pause/resume.** For the injected faults in `restore.py`'s `step_3()` (`replay()`, `_purge_tombstoned()`, and `psycopg.OperationalError` inside `settle_exited()`), blocked checks now pause as `restore_incomplete{restore_id, cause?}` without writing a hold, a `missing_references` entry, a new decision, or a `restore_record`. Resuming the same restore checks `log.resolved()` before appending a decision, so a durable decision whose reply was lost is flushed and not written twice. However, `release.settle_exited()` returning `False` (an unexited `sending`/`uncertain` right or commit-lock timeout) is **ignored** in `_complete()`, so the restore still writes its record and opens before the required barrier holds (`F-GP50-01`). Also, a proven restore paused in step 3 has no daemon command to resume while `upmsd` stays up; only restarting `upmsd` continues it (`F-GP50-07`). A paused restore cannot open a scope, decide an entry, or lose one through `_blocked_by()` / `_paused_by_a_block()`.
2. **Purge and closing older sends before the restore record.** Putting `_purge_tombstoned()` and `release.settle_exited()` before step 4 (`ops.run(..., operation="restore", ...)`) is the right order at every crash point:
   - Crash in `replay()`, `_purge_tombstoned()`, or `settle_exited()` leaves `restore_state = 'replaying'` and no `restore_record`; replay, purge, and `settle_exited` are idempotent on retry. Counts (`applied`, `decided`, `purged_payloads`) can be lower on retry, but they are not stored in `restore_record`.
   - Crash after `ops.run` writes `restore_record` and before `UPDATE upms_meta.restore_state SET state = 'open'` leaves the instance closed; on retry lines 997–1000 reuse the existing `restore` log entry's `args` idempotently.
   - None of the readers of `canonical.restore_record` I checked (`daemon.py`, `restore_coverage.py`, `reconcile.py`, `archive_ops.py`, `deletion.py`, `logged.py`, `restore.py`) treat it as proof of more than it is, once `settle_exited` actually enforces the barrier (`F-GP50-01`).
3. **`daemon.py` while paused and accounted refusals.** The daemon stays up for step 3 pauses (matching `"restore_id" in error.fields`, which no non-step-3 `restore_incomplete` inside `_start()` carries) and keeps `restore_pending = rid`. It admits `ping` (Wait — it does *not*! See `F-GP50-02`), `hostcheck` (owner-only, pre-existing), `status` (owner-only), `restore_acknowledge`, and `restore_attest_continuity`. Refusals carry only `error`, `restore_id`, and (for non-memory ops or daemon logs) an allowed `cause`, so no text or names leak. Three defects remain:
   - `ping` has `"mcp" in allowed`, so it enters `_closed_refusal()` and mutates the database on `cli` or raises `forbidden{session_required}` on un-sessioned `mcp` (`F-GP50-02`).
   - `_closed_refusal()` runs before `task_ref` validation and does not catch `UnicodeEncodeError`; a lone surrogate in `task_ref` crashes the refusal instead of returning a typed error (`F-GP50-03`).
   - `_dispatch()` calls the full `restore_status()` just to read `restore_incomplete`, so a partial DB outage on status tables escapes as raw `psycopg.OperationalError` (`F-GP50-05`).
   - On a replica-enabled instance, `_closed_refusal()` calls `release.account()` without `local_only=True`, so an unavailable replica makes it return `release_unavailable` (`F-GP50-06`).
4. **Ended key lease at `--reissue`.** Treating `lexical.LeaseEnded` as a passing block (not a loss) is right in every case I traced. `LeaseEnded` is raised only when `clock() >= deadline` (never for missing/destroyed keys, which raise `ScopeKeyAbsent`, or corrupt ciphertext, which raises `InvalidTag` / `payload_unavailable{reason: "integrity"}`). In `reads._text()`, the object file is fetched before `_payload_key()` runs, so a missing file already fails as `object` before a lease is taken. During step 3 `_blocked_by` maps `LeaseEnded` to `{}` (omitting `cause`, permitted by §18). During `--reissue`, `_raise_passing` re-raises it without calling `_replacement_lost()`.
5. **`history.py` visibility-first order.** Moving `_visible()` / `authz.require()` ahead of `delivery.read()` fixes the `get_evidence` / `get_history` leak when *another* scope is `restore_unresolved`. However, `reads.readable_scopes()` and the empty-`scopes` fallback (`authz.require_record_scope(conn, caller, home_scope)`) still run *before* lines 56–60, so when the caller's only readable scope (`home_scope`) is `scope_contained`, an erased or absent record still returns `scope_contained` instead of `not_found_or_unauthorized` (`F-GP50-04`). For the other single-target reads checked (`reads.expand`, `overview.get` with `revision`, `authz.explain`, and `op_expand` for coordination records), target visibility is checked first.
6. **SC-P36R-01 and changed U4 tests.** Agreed that SC-P36R-01 needed no product change: Amendment 17 (D-229) aligned U4 and BK-10 (c) with the existing §14.2 / §14.2 (d) start rules. The changed U4 tests genuinely verify the new oracles (single commit decision in both surviving log and safety archive, prior hold untouched, store-loss control with no safety archive and exact `unresolved_entries` / log list). One small test gap: `still_open` in `test_U4_unknown_keeps_what_an_earlier_restore_left_unresolved` skips `self.scope_refuses` because the held scope is `self.box.third` rather than `self.box.second` (`F-GP50-08`).
7. **Merge into F86 with P47, P47B, and P35.**
   - P50's `restore_pending` gate in `daemon.py:755-764` runs before P35's `replica.startup_replay` check (`daemon.py:766-775`), avoiding any access to `inst.logged` while paused.
   - P47B's `op_restore_resolve` bare accounting (`daemon.py:940-946`) cleanly accounts and re-raises `payload_unavailable{reason: "key"}` on an ended lease.
   - P47B's `_deliver_reissue` / `_finish_reissue` (`restore.py:1555-1580`) do not conflict with P50.
   - P50 + P47B interaction: `F-GP50-02` (`ping` entering `_closed_refusal`) and `F-GP50-03` (`task_ref` bypassing `_budget_task` / `task_ref_fits`).
   - `src/upms/history.py`, `src/upms/errors.py`, and `tests/test_contained_restore_db.py` in F86 match P50's report SHA-256s; `restore.py`, `daemon.py`, `README.md`, `test_upgrade_serving.py`, `test_restore.py`, and `test_restore_assembly.py` are merged with P47/P47B/P35.
8. **Still missing / unnecessary.**
   - Missing or unverified: the barrier enforcement in `F-GP50-01`; `F-GP50-02` to `F-GP50-04`; socket tests listed in P50 report §6 (`U4OverTheInstance`, `ReplicaArchiveContinuityLostAck`, `TheWayBack`, X12 `restore.after_purge`) and the four socket-dependent mutants in §9; a `BlockedReplay` case for a *proven* restore paused in step 3; real outages/kills; raw DB errors escaping `--reissue` untyped (noted in P50 report §5); pre-existing surviving mutant `p42_reissue_error_untyped` and pre-existing BK-4 failure (both noted in P50 report §§8–9); Amendment 11 choice 1's joint row (unratified).
   - Unnecessary: none of the product code is superfluous. `history.py` is outside Amendment 17 (an older D4 §§7.2/14.6 defect) but is a worthwhile fix once `F-GP50-04` is repaired. `replay()`'s new `conditions` dict is needed for X17's fourth run.

---

## Findings

### F-GP50-01 — High · `must`
**`release.settle_exited` return value is ignored, so an unclosed older send or lock timeout does not pause the restore**
- **Place:** `src/upms/restore.py:981-984` (and `src/upms/release.py:254-281`)
- **Case:** Suppose a `canonical.release_right` row is in `sending` or `uncertain` with a `send_owner_process` whose exit cannot be proved (or `committer._commit_lock.acquire` times out inside `settle_exited`). `settle_exited` returns `False` without raising. `_complete()` discards the return value, writes `canonical.restore_record`, and sets `upms_meta.restore_state.state = 'open'`. This breaks Amendment 17, D4 §14.4 step 3 ("Finish replay, the required purge and the barriers before step 4. Step 5 still requires the completed restore record.") and W-68's barrier gate.
- **How found:** Reasoned from source (`psycopg` is not installed in this export). Note that `settle_exited` also returns `False` when there are no blocking rows at all (`not gone`), so checking `if not release.settle_exited(...)` alone would wrongly pause normal restores.
- **Smallest repair:** After `release.settle_exited(committer, scopes)` inside `with step_3():`, check whether any `canonical.release_right` row for `tenant_id` in `('sending', 'uncertain')` with `release_scope_set ?| scopes` still exists; if so, raise `UpmsError("restore_incomplete", restore_id=restore_id)` (or add `cause="database"` if a DB/lock failure caused it). Add a W-68 test with an unexited `sending`/`uncertain` row and a matching mutant.

### F-GP50-02 — Medium · `must`
**`daemon._dispatch` routes `ping` into `_closed_refusal`, mutating the canonical store or returning `session_required`**
- **Place:** `src/upms/daemon.py:762` (with `OPERATIONS["ping"]` at `src/upms/daemon.py:2235`)
- **Case:** While a restore is paused in step 3:
  - `cli` calls `ping`. Because `"mcp" in ("cli", "mcp")` is true and `"ping"` is not in `("session_open", "begin_send", "end_send")`, `_closed_refusal` acquires `restore_lock`, increments `committer.generation`, inserts a `canonical.record` and size-only `canonical.release` row for `"ping"`, advances `upms_meta.tenant.last_position`, and returns an MCP envelope frame (or `release_unavailable` if the DB is blocked).
  - `mcp` calls `ping` before `session_open`. `_closed_refusal` calls `self._caller()`, raising `forbidden{reason: session_required}` instead of `restore_incomplete{restore_id}`.
- **How found:** Reasoned from source (`daemon.py:750-764, 1352-1370, 2235`).
- **Smallest repair:** Exclude `"ping"` from the `_closed_refusal` check (`op not in ("ping", "session_open", "begin_send", "end_send")`), so it returns bare `restore_incomplete{restore_id}` without touching the database.

### F-GP50-03 — Medium · `must`
**`_closed_refusal` skips `task_ref` validation and does not catch `UnicodeEncodeError`**
- **Place:** `src/upms/daemon.py:762-763` and `src/upms/daemon.py:1352-1370` (with `src/upms/protocol.py:52` and `src/upms/canonical.py:34`)
- **Case:** While a restore is paused in step 3, an authenticated `mcp` session (or `cli`) sends `{"id": 1, "op": "expand", "args": {"task_ref": "\ud800"}}`. `protocol.read_frame` accepts the valid JSON escape `\ud800`. `_closed_refusal` runs before `delivery.task_ref_fits` (`daemon.py:777`) and `_budget_task` (`daemon.py:1735`), so `self._refusal` passes `"\ud800"` into `canonical.dumps(["task-allowance", "\ud800"])`, raising `UnicodeEncodeError`. Because `_closed_refusal` only catches `(UpmsError, CommitterBusy, psycopg.Error)`, the error escapes to `serve()`'s `internal_error` handler and drops the connection with no reply.
- **How found:** **Reproduced** the `protocol.read_frame` -> `canonical.dumps` `UnicodeEncodeError` with a standalone Python probe; daemon control flow reasoned from source.
- **Smallest repair:** In `_closed_refusal`, validate `args.get("task_ref")` with `_budget_task` first (passing `None` on `UpmsError`), or always pass `task_ref=None` to `self._refusal` on a closed-restore refusal so a refused request does not touch `canonical.task_allowance` either.

### F-GP50-04 — Medium · `must`
**`history.py` leaks `scope_contained` before visibility when the caller's only readable scope (`home_scope`) is contained**
- **Place:** `src/upms/history.py:51-60`
- **Case:** A caller whose only readable scope is `home_scope`, while `home_scope` is `scope_contained`, calls `get_evidence(item=<erased or absent id>)` or `get_history(logical_id=<erased or absent id>)`. `reads.readable_scopes()` swallows `scope_contained` and returns `[]`. Line 54 calls `authz.require_record_scope(conn, caller, home_scope)`, which raises `scope_contained{restore_id}` before lines 56–60 (`_visible` / `authz.require`) run. D4 §§7.2 and 14.6 (and I-47) require `not_found_or_unauthorized` first.
- **How found:** Reasoned from `src/upms/history.py:51-60`, `src/upms/reads.py:147-158`, and `src/upms/authz.py:322-358`.
- **Smallest repair:** Move lines 56–60 (`if history: _visible(...) else: authz.require(...)`) above lines 52–55 (`scopes = reads.readable_scopes(...)`), and add a test case in `unseen_first` where `home_scope` is `scope_contained` and no other scope is readable.

### F-GP50-05 — Medium · `limit`
**`daemon._dispatch` calls the full `restore_status()` just to check `restore_incomplete`**
- **Place:** `src/upms/daemon.py:755-761` (calling `src/upms/restore.py:1810-1859`)
- **Case:** While `restore_pending` is set and the DB has a partial outage on `serving.e1_ready`, `serving.e2_ready`, `canonical.restore_record`, or `canonical.scope` (while the serving connection is still up), `restore_status()` raises `psycopg.OperationalError`. `_dispatch()` checks `inst.require_serving(registry=False)`, which still succeeds, and re-raises the raw error (closing the connection with `internal_error`) instead of returning `restore_incomplete` or `release_unavailable`.
- **How found:** Reasoned from source.
- **Smallest repair:** Query only `restore_id, state, unproven_interval FROM upms_meta.restore_state WHERE tenant_id = %s AND state <> 'open' ORDER BY started_at DESC LIMIT 1` inside `_dispatch()`.

### F-GP50-06 — Low · `limit`
**`_closed_refusal` writes accounting rows without `local_only=True` when a replica is configured**
- **Place:** `src/upms/daemon.py:1352-1370`, `src/upms/release.py:553`, `src/upms/committer.py:424`
- **Case:** On a replica-enabled instance paused in step 3, `release.account()` goes through `self.replica.transaction(...)`. If the replica is unavailable, accounting fails and `_closed_refusal` returns `release_unavailable` (safe, no leak, just unavailable).
- **How found:** Reasoned from source.
- **Smallest repair:** Document as a limit unless un-replicated accounting rows during pause are explicitly ratified.

### F-GP50-07 — Low · `limit`
**No owner command resumes a proven restore paused in step 3 while `upmsd` stays up**
- **Place:** `src/upms/restore.py:725-739, 756-759` and `src/upms/daemon.py:755`
- **Case:** A restore with `proof == 'proven'` and no `continuity_candidate` that pauses in step 3 cannot be resumed via `restore_acknowledge` (`row[4] != "unproven"`) or `restore_attest_continuity` (`offer is None`); the owner must restart `upmsd`. `BlockedReplay` only covers acknowledged unproven restores.
- **How found:** Reasoned from source and tests.
- **Smallest repair:** Note as a limit (restart does resume it) and add a proven-restore pause/resume test to `BlockedReplay`.

### F-GP50-08 — Low · `wish`
**`still_open` does not check owner refusal on `self.box.third` in `test_U4_unknown_keeps_what_an_earlier_restore_left_unresolved`**
- **Place:** `tests/test_upgrade_serving.py:619-638`
- **Case:** `still_open` checks `if scope == self.box.second: self.scope_refuses(self.wired(owner))`, so for `self.box.third` it checks `status["restore_unresolved"]` and `inst.logged.contained`, not that an ordinary owner access in that scope is actually refused `restore_unresolved`.
- **How found:** Read `tests/test_upgrade_serving.py:619-638`.
- **Smallest repair:** Assert a refused owner access against a record in `self.box.third` (e.g., `self.box.rows["apart"]`).

### F-GP50-09 — Low · `limit`
**Unverified socket tests and environment limits**
- **Place:** P50 report §§6, 8, 9; `tests/test_upgrade_serving.py` (`U4OverTheInstance`, `TheWayBack`), `tests/test_restore_assembly.py` (`ReplicaArchiveContinuityLostAck`, X12 `restore.after_purge`).
- **Case:** Those socket tests and the four socket-dependent mutants (`p36r2_open_before_the_purge`, `p36r2_purged_after_the_opening`, `c16a_missing_row_runs_like_startup`, `c16c6c_r3_rl1_restore_skips_containment`) have not been run. Pre-existing `p42_reissue_error_untyped` survives and the BK-4 test fails (`unknown_custody`) on both P50 and F77.
- **How found:** Read P50 report and source; no `psycopg` in this export.
- **Smallest repair:** Run the listed socket tests and mutants in an environment that allows Unix sockets and has `psycopg`.

---

## Files read, commands run, and not examined

- **Read:** `scratch/P50.diff`, `workplans/active/UPMS_Increment_16c_Boost_P50_Report_2026-12-24.md`, `scratch/UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P47_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P47B_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P35_Report_2026-12-26.md`, `src/upms/daemon.py`, `src/upms/restore.py`, `src/upms/history.py`, `src/upms/errors.py`, `src/upms/logged.py`, `src/upms/release.py`, `src/upms/authz.py`, `src/upms/lexical.py`, `src/upms/committer.py`, `src/upms/delivery.py`, `src/upms/crypto.py`, `src/upms/restore_coverage.py`, `src/upms/protocol.py`, `src/upms/canonical.py`, and targeted sections of `src/upms/capture.py`, `src/upms/cli.py`, `src/upms/reads.py`, `src/upms/restore_command.py`, `src/upms/overview.py`, `src/upms/coordination.py`, `src/upms/search.py`, `src/upms/discover.py`, `src/upms/recovery_log.py`, `src/upms/lifecycle.py`, `src/upms/deletion.py`, `src/upms/scope_controls.py`, `src/upms/archive_ops.py`, `tests/test_restore_assembly.py`, and `tests/test_upgrade_serving.py`.
- **Ran:** directory listing, `grep` searches, `sha256sum` on F86 files, and two short pure-stdlib Python probes (`protocol.read_frame` -> `canonical.dumps` on `\ud800`, and `errors.restore_diagnostic` on valid/invalid `restore_id` and `cause`). An attempted probe importing `psycopg` failed (`ModuleNotFoundError: No module named 'psycopg'`).
- **Not examined:** No test modules or suites were run (per brief and absent `psycopg`); no Unix-socket tests; no live PostgreSQL, KMS, disk, or process-kill faults; no full read of `tests/review_mutants.py` beyond the diff; no `.dev/logs/` contents.

---

## Closing questions

- **Material findings:** `F-GP50-01` (High, `must`), `F-GP50-02` (Medium, `must`), `F-GP50-03` (Medium, `must`), `F-GP50-04` (Medium, `must`), `F-GP50-05` (Medium, `limit`), `F-GP50-06` (Low, `limit`), `F-GP50-07` (Low, `limit`), `F-GP50-08` (Low, `wish`), `F-GP50-09` (Low, `limit`). No agents were launched.
- **Realized results / null envelope:** This review inspected source, diff, report, and Amendment 17, plus one reproduced pure-stdlib probe (`protocol.read_frame` -> `canonical.dumps` on `\ud800`) and one `restore_diagnostic` probe. Not examined: execution of any database, daemon, socket, mutant, or real-outage tests; production data; timing; full `review_mutants.py`.
- **Variants:** One candidate reviewed (P50 merged into F86), compared against its base diff (`scratch/P50.diff`, F77 -> P50) and Amendment 17 draft 9. No variants were generated or selected.
- **Tensions against accepted authority:** Checked Amendment 17 draft 9 (D-229) including its own recorded search table against D4 0.85, Amendment 8, and BK-10 (c), and checked D4 §§7.2 and 14.6 in `src/upms/history.py` and `src/upms/authz.py`. Could not reach D1/D2 full texts or external ratification records outside this export's inspected files (no D1/D2 judgment was required). No `SERIOUS CHALLENGE` to accepted authority was found; all findings are implementation or test defects against D-229 and D4 §§7.2/14.6.

