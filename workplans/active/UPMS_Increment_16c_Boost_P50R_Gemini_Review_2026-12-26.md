# Review of piece P50R and two lead repairs (P43R4 and `_refusal`)

**Verdict: NO-PASS** (1 `must` finding: `F-GP50R-01`, in Subject B).

Governing protocol: SSDP 7.2.1. Reviewer: Gemini Helium (outside reviewer); Claude authored the code and tests. Reviewed against the F96 export, `scratch/P50R.diff`, `scratch/P43R4.diff`, and Amendment 17 draft 9 (`scratch/UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md`). No other agents were launched, and no test suites or sockets were run.

- **Subject A (P50R):** All three reproducible `must` findings (`F-GP50-01`, `-02`, `-04`), `F-GP50-05`, `F-GP50-07` (test + limit), and `F-GP50-08` are repaired; `F-GP50-03` is rightly answered as not reproducible during a paused restore; `F-GP50-06` remains a disclosed limit. No new `must` in Subject A.
- **Subject B (P43R4):** All four broad `_log_answers()` wrappers from `F-GP43R3-01` are removed and `F-GP43R3-04` is repaired (`src/upms/index_reference.py:52`). However, `F-GP43R3-02` is **not** completely repaired: `restore.py:1520` / `logged.py:735` (explicitly named in `F-GP43R3-02`) still leaks raw `CopyUnavailable`, alongside other unwrapped or over-broad log sites listed in `F-GP50R-01`.
- **Subject C (`_refusal`):** Sound for its job. Valid `task_ref` values stay accounted to the caller's session and task; malformed values fall back to `task_ref=None` (the `"default"` bucket) on the caller's session. A related gap remains on the **success** path of `save_note`, `add_rendering`, and `expand` (`F-GP50R-02`).

---

## 1. Status of findings F-GP50-01 to -08

| Finding | Status | Basis in F96 |
| --- | --- | --- |
| **F-GP50-01** (High) | **Repaired** | `release.settle_exited` (`src/upms/release.py:299-341`) returns `Settled(ended, left)` with `__bool__` returning `ended > 0` (preserving truthiness for `hold` and `_wait`). It returns `(0, 0)` when no blocking rows exist, `(0, len(rows))` when none can be shown exited, `(0, None)` when the commit lock times out, and `(len(gone), len(rows) - len(gone))` otherwise. `restore.py:981-984` pauses with `restore_incomplete{restore_id}` whenever `older.left != 0`. |
| **F-GP50-02** (Medium) | **Repaired** | `src/upms/daemon.py:763` now checks `op not in ("ping", "session_open", "begin_send", "end_send")`, so `ping` returns bare `restore_incomplete{restore_id}` (or `restore_unproven`) without entering `_closed_refusal` or writing to the database. |
| **F-GP50-03** (Medium) | **Rightly answered otherwise** | `_closed_refusal` (`src/upms/daemon.py:1365`) calls `self._caller()` for `mcp`, and `session_open` is refused while paused (`daemon.py:763`), so no `mcp` connection can hold a session during a paused restore. `cli` has `session_id = None`, so `delivery.allowance` (`src/upms/delivery.py:256-257`) returns `None` without calling `canonical.dumps`. The real defect in ordinary service is handled by Subject C. |
| **F-GP50-04** (Medium) | **Repaired** | `src/upms/history.py:52-60` now checks `_visible()` / `authz.require()` before `reads.readable_scopes()` and `authz.require_record_scope()`. Inside `_visible()` (`src/upms/history.py:173-179`), if no revision is readable or deletion-linked, it calls `authz.require(conn, caller, rev, "r")` only for revisions where `"r" in authz.rights_on(conn, caller, rev)`. |
| **F-GP50-05** (Medium) | **Repaired** | `src/upms/daemon.py:758-759` replaces the full `restore_status()` call with a single-row query for `state, unproven_interval FROM upms_meta.restore_state WHERE restore_id = %s`. |
| **F-GP50-06** (Low) | **Limit (unchanged)** | `_closed_refusal` still accounts through the replica; if the replica is unavailable it returns `release_unavailable` (safe, no leak). Disclosed in the P50R report. |
| **F-GP50-07** (Low) | **Repaired as test + limit** | `PausedProvenRestore.test_W68_a_proven_restore_is_paused_and_goes_on_at_the_next_start` tests pausing and resuming a proven restore on restart. Only a restart resumes a proven restore while `upmsd` stays up; disclosed as a limit. |
| **F-GP50-08** (Low) | **Repaired** | `tests/test_upgrade_serving.py:387-392, 634` now calls `self.scope_refuses` for both `self.box.second` (`"elsewhere"`) and `self.box.third` (`"apart"`). |

---

## 2. Answers to brief questions 2–6

### 2. Can a restored instance open while an earlier sender may still be sending, or stay closed for ever?
- **Opening beside an earlier sender: no.** In `src/upms/restore.py:981-984`, `_complete()` calls `release.settle_exited(committer, scopes)` for all scopes of the tenant and refuses to proceed unless `older.left == 0`. Alive senders, `uncertain` rows whose process cannot be shown exited, malformed/unreadable process names (probed: `"no process"`, `""`, `"abc:123:def"`, `"1:2"` all return `False` from `process.exited`), and commit-lock timeouts (`left is None`) all keep the restore in `replaying` with no `restore_record`. Database errors are caught by `step_3()` and pause as `restore_incomplete{restore_id, cause: "database"}`.
- **Staying closed for ever without an owner action that helps: yes.** A `canonical.release_right` row in `sending`/`uncertain` with an unprovable `send_owner_process` (or a bare PID reused by an unrelated long-running process, or an unreadable `/proc/<pid>/stat`) keeps `older.left > 0` on every restart. Neither `restore_incomplete{restore_id}` nor `status` tells the owner why it is paused, and no owner command clears it. This matches Amendment 17's stated scope ("Not part of this vote: A way past a lasting block"). Similarly, a proven restore paused in step 3 has no owner command to retry without restarting `upmsd` (`F-GP50-07`).

### 3. What does each caller learn while the restore is paused?
- **`ping` (`cli`, `mcp`, `capture`, `indexer`):** When `state == "replaying"`, returns bare `restore_incomplete{restore_id}` with no `cause`, no content, and no DB write. When `state == "closed_unproven"`, returns `restore_unproven{restore_id, interval}` (`daemon.py:756-761`; see `F-GP50R-04`).
- **`hostcheck` (`cli`):** Admitted at `daemon.py:754-755`, requires owner (`daemon.py:839`); non-owners get `forbidden`.
- **`status` (`cli`):** Admitted at `daemon.py:756`, returns `restore_status` only if `self.owner == backup._owner(...)`; non-owners get `forbidden` (`daemon.py:854-861`).
- **`restore_acknowledge` / `restore_attest_continuity` (`cli`):** Re-authenticate the owner credential before acting.
- **`agent` (`mcp`):** `session_open`, `begin_send`, and `end_send` return bare `restore_incomplete{restore_id}` (or `restore_unproven`). All other `mcp`-allowed operations enter `_closed_refusal`, call `self._caller()`, and raise `forbidden{reason: "session_required"}` because no session can be open while paused.
- **`owner` (`cli`):** All `"mcp"`-allowed operations other than `ping`, `session_open`, `begin_send`, and `end_send` (including `get_history`, `get_evidence`, `expand`, `search`, `discover`, `get_overview`, `get_context`, `save_checkpoint`, `explain_access`) enter `_closed_refusal`, write a size-only release row, and return the MCP envelope carrying `restore_incomplete{restore_id}` (or `release_unavailable` if accounting fails). Owner-only non-`"mcp"` operations return bare `restore_incomplete{restore_id}` (or `restore_unproven`). No record text, scope name, or diagnostic leaks.
- **`get_history` and `get_evidence` on a closed scope (when the instance is open):** Target visibility is now checked before `readable_scopes` / `require_record_scope`. An absent or unauthorized record returns `not_found_or_unauthorized` even when the caller's `home_scope` is contained. A caller with `"r"` on a revision (including suppressed records and redacted metadata under `route="inspection"`) gets `scope_contained{restore_id}`. A deleted (non-redacted) record returns `not_found_or_unauthorized` because `rights_on` is empty and `deleted_link` (`src/upms/authz.py:410`) returns `False` when contained. Nothing of a closed scope is shown to someone who may not know of it or hidden from someone who may.

### 4. Restore command and its job: is it safe as a limit that the job goes on when only the command is killed?
- `src/upms/cli.py:474-487` spawns `python -m upms.daemon --config ... --restore-job ...` via `subprocess.run` without `process.end_with(parent)` or signal forwarding.
- **For data integrity and lock safety, yes:** the job retains `.cutover`, `backup_work.producer`, and the scratch `lock` file, so a concurrent restore or `upmsd` startup is refused as busy. If stdin closes on kill, `_approved` (`restore_command.py:440`) returns `False` (`not_confirmed`), `_live_proof` (`restore_command.py:678`) raises `forbidden{reauthentication_required}`, and `_question` (`restore.py:408`) returns `None` (treated as unproven, never `yes`). On exit, `cluster()` stops its disposable PostgreSQL server and `_discard_stage()` removes staging.
- **For operator expectations, it is a real limit (`F-GP50R-03`):** killing only the `upms` command PID *after* confirmation/credential entry (e.g. a supervisor sending SIGTERM to the parent PID) does **not** cancel the restore; the child job still runs to completion, stops the live instance, and replaces `data_dir` (then raises an uncaught `BrokenPipeError` at `restore_command.py:981` when printing to the closed stdout pipe).

### 5. Subject B: every remaining place on either side of `recovery_log_unavailable`
- All four broad wrappers from `F-GP43R3-01` are gone (`logged.py:379`, `restore.py:1079`, `restore.py:1498`, `daemon.py:1163`).
- `index_reference._without_outer` (`src/upms/index_reference.py:52`) now uses `regex.match(r"[\p{P}\p{White_Space}]", c)`, matching `analyzer._OUTER` (`src/upms/analyzer.py:32`; probed on `"\u2e53"` and `"部"`).
- **Remaining places on both sides are listed together in `F-GP50R-01` below.** Most importantly, `restore.py:1520` / `logged.py:735` (from `F-GP43R3-02`) was missed.

### 6. Subject C: does `_refusal` stay accounted to the right session and task?
- **Yes.** In `src/upms/daemon.py:1350-1356`, `_refusal` validates `task_ref` with `_budget_task(task_ref)` and falls back to `None` only on `UpmsError`.
  - A valid `task_ref` (1–128 UTF-8-encodable chars, no NUL) is passed unchanged to `delivery_service.acknowledge`, accounting the refusal to `caller.session_id` and `task-key-v1:<hmac(task_ref)>`.
  - A malformed `task_ref` (`"\ud800"`, `"a\x00b"`, `""`, `>128` chars, non-str) becomes `None`, accounting the refusal to `caller.session_id` under the `"default"` bucket — matching `daemon.py:783`, `800`, and the other handlers.
- However, the **success** path of `save_note`, `add_rendering`, and `expand` (including coordination records routed through `overview.get`) still skips `_budget_task` (`F-GP50R-02`).

---

## 3. Findings

### F-GP50R-01 — Medium · `must`
**Unwrapped/incomplete log error handling remains — including `restore.py:1520` / `logged.py:735` missed from `F-GP43R3-02` — plus one over-broad `_log_answers()` wrapper**

- **Side 1 — failing log reads/writes that do not return `recovery_log_unavailable`:**
  1. `src/upms/restore.py:1520` and `src/upms/logged.py:735` (`_resolve_serialized` → `ops._pending_for(binding)` → `self.log.pending_position(...)`): **not wrapped**. Explicitly named in `F-GP43R3-02` (`restore.py:1510` in F93). When `self.log._uncertain` matches `(principal, request_ref)`, `pending_position` raises raw `rl.CopyUnavailable` (`src/upms/recovery_log.py:552`). Direct `restore.resolve(...)` leaks raw `CopyUnavailable`; through `op_restore_resolve`, it skips `self._refusal(..., bare=True)` accounting at `daemon.py:985` and falls through to `daemon.py:813`.
  2. `src/upms/deletion.py:976-982` (`deferred_result`): catches `OSError`, not `rl.CopyUnavailable`. (Latent today because `log.entry` reads only the local file.)
  3. `src/upms/restore.py:757` (`attest_continuity`): `ops.log.entries()` is unwrapped; a local log read error raises raw `OSError` past `daemon.py:813`.
  4. `src/upms/restore.py:965-967` (`_complete`, `source_stage=True`): `log.entries()` is outside `step_3()` and unwrapped (only caught when called through `restore_command.checked`).
  5. `src/upms/restore.py:1002` (`_complete`, step 4): `log.entries()[head:]` is outside `step_3()` and unwrapped; a failing read raises raw `OSError` instead of `recovery_log_unavailable` / `restore_incomplete`.
  6. `src/upms/backup.py:1830-1831` (`_reconcile_log`): `self.ops.log.entry(pos)` and `self.ops.log.flush_pending()` are unwrapped; raises raw `OSError` / `CopyUnavailable`.
  7. `src/upms/backup.py:1988` (`locked`): `self.ops.log.entries()` is unwrapped; raises raw `OSError`.
  8. `src/upms/backup.py:2045, 2059-2065` (`run`): `os.path.getsize(self.ops.log.local.path)` is caught by `except (OSError, psycopg.Error, UpmsError)` and relabeled as `archive_failed` with `default_reason="incomplete"` instead of `recovery_log_unavailable`.
  9. `src/upms/lifecycle.py:654` (`_awaits_reissue`: `ops.log.entry(...)`) and `src/upms/lifecycle.py:664` (`expire_stages`: `ops.log.entries()`): unwrapped; raises raw `OSError` during startup `recover_payloads()` or background expiry.
  10. `src/upms/archive_ops.py:283` (`publish_disable_markers`): `inst.logged.log.entries()` is unwrapped.
  11. `src/upms/daemon.py:365` (`_start`, `except CopyUnavailable:` branch): `local.raw()` is unwrapped; raises raw `OSError` at startup.
  12. `src/upms/daemon.py:813-815` (`_dispatch`): on an ordinary (non-restored) instance, `LogError` and `CopyUnavailable` from non-`restore_operation` requests are re-raised untyped instead of returned as `recovery_log_unavailable`. (Pre-existing; also noted in `F-GP43R3-05`.)

- **Side 2 — non-log faults that still enter `_log_answers()`:**
  1. `src/upms/logged.py:627-634` (`retry_replica`): `self.reload_restore_state()` sits inside `with self._log_answers():` (unlike `logged.py:623`, which calls it outside). `reload_restore_state()` runs SQL queries and already wraps its own `self.log.entries()` and `recontain()`. (In practice `psycopg` raises `psycopg.Error`, not `OSError`, so risk is low.)
  2. `src/upms/logged.py:340-341` (`_run`): `self.log.prepare_operation(body, self.hook)` wraps `self.hook` inside `_log_answers()` (same for `self.hook` inside `append`/`flush_pending`, minor).
  - Checked and clean for completeness: `logged.py:349-354` (`handler.cancellation_admission` does SQL only, no `OSError`/`CopyUnavailable`); `deletion.py:846-847` (`admitted_at` missing/invalid timestamp is an intentional log-integrity refusal).

- **Concrete case:** After a local write failure leaves `log._uncertain` set for an owner's `restore_resolution`, calling `restore.resolve(...)` with that same binding runs `ops._pending_for(binding)` at `restore.py:1520` before `_operation_lock()` settles `_uncertain`, raising raw `rl.CopyUnavailable` instead of `UpmsError("recovery_log_unavailable")`.
- **How found:** Reasoned from full `.log.` and `_log_answers` sweeps across `src/upms/` (and reading `recovery_log.py:546-553`).
- **Smallest repair:** Wrap `self.log.pending_position(...)` at `logged.py:735` in `with self._log_answers():` (and add a `test_p43r2` assertion for `ops._pending_for` raising `CopyUnavailable`), wrap items 3–11 on Side 1 (plus catch `rl.CopyUnavailable` at `deletion.py:981`), return `log_refusal(error)` on ordinary instances at `daemon.py:813-815`, and move `self.reload_restore_state()` at `logged.py:634` outside `with self._log_answers():`.

### F-GP50R-02 — Medium · `limit`
**Malformed `task_ref` (`"\ud800"` or `"\x00"`) still crashes the success path of `save_note`, `add_rendering`, and `expand` (and coordination `expand`)**

- **Place:** `src/upms/daemon.py:1422-1423, 1464` (`_save_agent_text` / `_capture_ack`), `src/upms/reads.py:271-273` (`check_args`), and `src/upms/overview.py:537` (`overview.get` when reached from `op_expand` at `daemon.py:1822-1825`).
- **Concrete case:** All three validators check only `isinstance(task_ref, str) and 0 < len(task_ref) <= 128`, omitting the `"\x00"` and UTF-8 checks that `_budget_task` (`daemon.py:2161-2169`) enforces. If `save_note` or `add_rendering` succeeds with `task_ref="\ud800"` or `"a\x00b"`, `_capture_ack` passes it raw to `delivery.acknowledge` **after** the write has already committed, raising `UnicodeEncodeError` in `canonical.dumps(["task-allowance", "\ud800"])` or `psycopg.DataError` from `legacy = "task:" + task_ref` in SQL (`delivery.py:263-264`). Similarly, `expand` on a readable revision or coordination record reaches `delivery.allowance` with the raw `task_ref`. (All other handlers in `daemon.py` call `_budget_task` upfront.)
- **How found:** **Reproduced** `protocol.read_frame` accepting `"\ud800"` and `"a\x00b"` and `canonical.dumps(["task-allowance", "\ud800"])` raising `UnicodeEncodeError`; control flow reasoned from source (`psycopg` is absent in this export).
- **Smallest repair:** Call `_budget_task(args.get("task_ref"))` upfront in `_save_agent_text` and `op_expand` (or add `"\x00"` and UTF-8 checks to `reads.check_args`, `_save_agent_text`, and `overview.get`).

### F-GP50R-03 — Low · `limit`
**Killing only the `upms restore` command PID leaves `--restore-job` running**

- **Place:** `src/upms/cli.py:474-487` and `src/upms/restore_command.py:981`.
- **Concrete case:** A supervisor sends SIGTERM/SIGKILL only to the `upms` command PID after prompts are answered. Because `_spawn_restore_job` uses `subprocess.run` without process-death binding or signal forwarding, the child `--restore-job` keeps holding the locks, proceeds to stop the live instance and replace `data_dir`, and exits with an uncaught `BrokenPipeError` when printing the result JSON. Data stays consistent; only cancellation expectations fail.
- **How found:** Reasoned from `cli.py:474-487` and `restore_command.py:438-442, 678, 981`.
- **Smallest repair:** Document as a limit, or have the parent forward SIGTERM gracefully (or bind the child to parent exit cleanly without leaving an unstopped postmaster).

### F-GP50R-04 — Low · `limit`
**`ping` reveals `restore_id` and `unproven_interval` to un-sessioned `mcp`, `capture`, and `indexer` connections while `state == "closed_unproven"`**

- **Place:** `src/upms/daemon.py:756-761`.
- **Concrete case:** While a restore awaits unproven acknowledgment, an un-sessioned `mcp`, `capture`, or `indexer` connection sends `ping`. Because the `pending` gate runs before `op_ping`, it returns `restore_unproven{restore_id, interval}` (pre-existing before P50R). Amendment 17 §18 states the restore identity grants no access, and no content or scope name is disclosed.
- **How found:** Reasoned from `src/upms/daemon.py:756-761`.
- **Smallest repair:** Document as a limit (consistent with `restore_incomplete{restore_id}` on `ping`).

### F-GP50R-05 — Low · `limit`
**Unverified tests and missing environment dependencies**

- **Place:** P50R report §4; `tests/test_logged.py`.
- **Case:** `psycopg` and `Stemmer` are absent in this export, and Unix-socket tests were not run in P50R (`U4OverTheInstance`, `test_deletion`, `p36r3_pending_restore_misnamed`), plus two pre-existing failures (`...loses_its_registry_session_stops_at_once...`, `test_W39_the_refusals_last_until...`). Also `test_p43r2_a_replay_and_a_resolution_are_typed` sets `flush_pending.side_effect = entry.side_effect = error` together and does not test `ops._pending_for` raising `CopyUnavailable`.
- **How found:** Read P50R report §4 and `P43R4.diff`; verified absent `Stemmer` on probe.
- **Smallest repair:** Run the socket tests and add a `_pending_for` `CopyUnavailable` assertion in an environment with `psycopg` and Unix sockets.

---

## 4. Files read, what I ran, and what I did not examine

- **Read:** `scratch/P50R.diff`, `scratch/P43R4.diff`, `scratch/UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P50R_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P50_Gemini_Review_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P43R3_Gemini_Review_2026-12-26.md`; full `src/upms/history.py`, `src/upms/process.py`, `src/upms/restore_command.py`, `src/upms/canonical.py`, `src/upms/refsize.py`; targeted sections of `src/upms/daemon.py`, `src/upms/release.py`, `src/upms/restore.py`, `src/upms/logged.py`, `src/upms/recovery_log.py`, `src/upms/authz.py`, `src/upms/reads.py`, `src/upms/delivery.py`, `src/upms/deletion.py`, `src/upms/lifecycle.py`, `src/upms/backup.py`, `src/upms/archive_ops.py`, `src/upms/cli.py`, and `src/upms/index_reference.py`.
- **Ran:** directory listing (`scratch/`); `grep` sweeps for `settle_exited`, `_log_answers`, `.log.`, `_pending_for`, `_refusal`, `_closed_refusal`, `restore_pending`, `recovery_log_unavailable`, `CopyUnavailable`, `release_scope_set`, `task_ref`, `upms.daemon`, `input(`, and `_OUTER`; `sha256sum` on P50R report files; short pure-Python probes for `canonical.dumps` on invalid `task_ref`, `protocol.read_frame` on `"\ud800"` and `"a\x00b"`, `process.exited` on edge-case strings, and `regex.match(r"[\p{P}\p{White_Space}]", ...)` on `"\u2e53"` and `"部"`. An import probe for `index_reference` failed (`ModuleNotFoundError: No module named 'Stemmer'`).
- **Not examined:** No test modules or suites, no PostgreSQL or Unix-socket runs, no mutant runs, no live kills or real outages, no full read of D1 1.22, D2 1.18, D4 0.85, evidence 1.89, or Amendments 1–10, 12–16, 19–20, and no read outside the workspace export.

---

## Closing answers

- **Material findings:** `F-GP50R-01` (Medium, `must`), `F-GP50R-02` (Medium, `limit`), `F-GP50R-03` (Low, `limit`), `F-GP50R-04` (Low, `limit`), `F-GP50R-05` (Low, `limit`). No agents were launched.
- **Realized results / null envelope:** No product tests or gate evidence were produced, run, or prepared. Only source inspection, `grep`/`sha256sum` checks, and four short pure-Python probes (`canonical.dumps`, `protocol.read_frame`, `process.exited`, `regex.match`) were run. Not examined: PostgreSQL, Unix sockets, `Stemmer`, full test modules, mutants, timing, or real kills/outages.
- **Variants evaluated:** None (one merged F96 snapshot reviewed against `P50R.diff` and `P43R4.diff`; no edits or variant runs).
- **Accepted authority tensions:** Checked Amendment 17 draft 9 (including its recorded table against D4 0.85, Amendment 8, and BK-10 (c)) and the code paths against D4 §§7.2, 13.1, 13.2, 14.4, 14.6, and 18. Could not reach D1 1.22, D2 1.18, full D4 0.85, evidence 1.89, or the ratification records outside this export. No `SERIOUS CHALLENGE` to accepted authority was found.
