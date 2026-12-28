Governing protocol: SSDP 7.2.1.

# Review: P47H — replies during an outage (Amendment 14)

**Verdict: NO-PASS** (two `must` findings: **F-GP47H-01** and **F-GP47H-02**).

No loop, double accounting, weakened right check, or unproved disclosure was found in `_still_true` / `RetryReply`, and the lead's reading of Amendment 14 for decided-result delivery refusals is right. Two paths can still let a `recovery_log_unavailable` refusal (or an unhandled `LogError`) leave beside an open send when a committed removal's log entry cannot be read.

---

## Findings

### F-GP47H-01 · High · must · A restore's resumed child whose log entry cannot be read bypasses its fence

- **Where:**
  - `src/upms/restore.py:1513` (`resolve` calls `_reissue_entry(ops, parent["position"])`, which calls `ops.log.entries()`)
  - `src/upms/restore.py:1574` (`_deliver_reissue` calls `_reissue_entry(ops, row[4])`, outside `ops._reply_errors(child, nid, transmitter)` at line 1608)
  - `src/upms/logged.py:456-457` (`_retry_pending` returns early on `if entry is None: return` even when `watch_fence=True` and `row is not None and row[1] == "committed"`)
- **Concrete case:** A restore resolution `R` committed with `choice="reissue"`. Its reissued child `N` (for example a retraction, redaction, deletion barrier, or scope control) already committed while an earlier send is still `sending`. On a retry of `restore_resolve`:
  1. If reading `N`'s log entry raises `OSError` or `CopyUnavailable`, `_reissue_entry` calls `ops.log.entries()` and raises `UpmsError("recovery_log_unavailable")` before `N`'s fence is ever checked. `op_restore_resolve` (`src/upms/daemon.py:988-992`) catches `recovery_log_unavailable` and sends a bare refusal immediately beside the open send.
  2. Even if `ops.log.entries()` succeeds at line 1513 and `ops.log.entry(position)` fails inside `_retry_pending(child, nid, transmitter, watch_fence=True)` at line 1515, `_retry_pending` sees `entry is None` and returns `None` without calling `_reply_fence(conn, None, row, ...)`. Execution then enters `_deliver_reissue`, where line 1574 calls `_reissue_entry` again outside `ops._reply_errors`; if the entry is still unreadable, `recovery_log_unavailable` again leaves immediately beside the open send.
- **How established:** `_retry_pending` returning without calling `cutoff_at` or `wait_for_senders` when `entry is None` and `row` is `committed` was **reproduced** in a stubbed Python probe (Probe 1 below). The `restore.resolve` / `_deliver_reissue` path through `_reissue_entry` was **reasoned** from `src/upms/restore.py:1502-1518, 1574-1610` and `src/upms/daemon.py:982-992` (importing `restore.py` directly failed under the system Python 3.10 without project dependencies).
- **Smallest repair:**
  1. In `src/upms/logged.py:456-457`, when `entry is None` and `watch_fence` is true and `row is not None and row[1] == "committed"`, call `self._reply_fence(conn, None, row, request_id, transmitter)` before returning.
  2. In `src/upms/restore.py`, guard `_reissue_entry` at lines 1513 and 1574: on `UpmsError("recovery_log_unavailable")` when `parent` is readable, derive the child's `(principal, request_ref)` from `parent` and `ops.log.entry(parent["replayable_state"]["old_position"])` (avoiding reading the child's entry), query `row = ops.committer.stored(...)`, and if `row is not None and row[1] == "committed"`, call `ops._reply_fence(conn, None, row, nid, None)` before re-raising `recovery_log_unavailable`.

### F-GP47H-02 · Medium · must · A damaged/invalid-chain log entry (`LogError`) bypasses `_reply_fence`

- **Where:** `src/upms/logged.py:530` (`_reply_entry` catches `(OSError, rl.CopyUnavailable)` only, not `rl.LogError`).
- **Concrete case:** A removal committed (`row[1] == "committed"`) with an open send. Its local log frame or a part fails authentication/parsing in `RecoveryLog.entry` (`src/upms/recovery_log.py:527` raises `LogError(reason="invalid_chain")`). Both `_watch_fence` and `_reply_errors` call `_reply_entry`; `LogError` escapes both without calling `_reply_fence`. On a restored instance or restore operation, `Connection._dispatch` (`src/upms/daemon.py:825-827`) immediately returns `recovery_log_unavailable` beside the open send. On a non-restored ordinary operation, `LogError` is re-raised unhandled out of `_dispatch`.
- **How established:** **Reproduced** in a stubbed Python probe (Probe 2 below) that `LogError(reason="invalid_chain")` escapes `_reply_entry` when `row` is `committed`; the downstream `_dispatch` reply is **reasoned** from `src/upms/daemon.py:825-828`.
- **Smallest repair:** Catch `rl.LogError` alongside `(OSError, rl.CopyUnavailable)` in `src/upms/logged.py:530` so `_reply_entry` returns `(None, row)`. `_reply_fence` then waits for open sends (returning bare `barrier_deadline_failed` at the deadline); once the fence is clear, `_stored`/`_run` still raises the original `LogError` for proved damage.

### F-GP47H-03 · Low · limit · Revoked right during accounting reports `release_unavailable` instead of the authorization code

- **Where:** `src/upms/logged.py:474-475` and `src/upms/daemon.py:1371-1373`.
- **Concrete case:** A refusal carrying `pending:true` and `request_id` is authorized in `_reply_errors`, then the caller's right is withdrawn before `release.account` runs. `_still_true` calls `_authorize_reply` inside `validate(txn)` and raises `forbidden` / `not_found_or_unauthorized` / `restore_unresolved`. `daemon._refusal` catches `except UpmsError:` when `validate is not None` and turns it into bare `release_unavailable`.
- **How established:** **Reasoned** from `src/upms/logged.py:474-475`, `src/upms/release.py:574-576`, and `src/upms/daemon.py:1371-1373`. No phase, `request_id`, or outcome is disclosed — it is strictly safer than before, only less specific on the error code.
- **Smallest repair:** None required for safety. If the exact authorization code is desired, let `daemon._refusal` re-raise when `validate` raised an authorization/containment error (without recording a size-only entry).

### F-GP47H-04 · Low · limit · Pre-existing: kit confirmation stays reusable after a failing `finish` on a confirming disable

- **Where:** `src/upms/daemon.py:1160-1182` (`op_backup_config_set`).
- **Concrete case:** Moving `inst.retry_replica()` into `finish` did not change its order relative to `if confirming: self._kit_public = None`. If a confirming disable commits and then fails in `finish`, `self._kit_public` is not cleared. On retry with the same `request_id`, `inst.logged.known(self.owner, request)` is `True`, so `confirming` is `False` and `self._kit_public` stays set and usable for a different `request_id` on the same connection.
- **Note:** Unlike the other probes in `scratch/review_probes.py`, `KitRepeat` was not added as a test in `scratch/P47H.diff`.
- **How established:** **Reasoned** from `src/upms/daemon.py:1158-1183` and `scratch/P47H.diff`.
- **Smallest repair:** Clear `self._kit_public` when the confirming request is known to have committed (for example, once `inst.logged.known` sees the committed row), or consume it per request.

### F-GP47H-05 · Low · limit · Re-dispatch after `RetryReply` on `delete_confirm` can hit token expiry before `_watch_fence`

- **Where:** `src/upms/daemon.py:1650-1654` (`op_delete_confirm`).
- **Concrete case:** A `deletion_barrier` commits between refusal selection and `release.account`, so `_still_true` raises `RetryReply` and `_dispatch` re-runs `op_delete_confirm`. Outside restore, `deletion.historical_confirmation` returns `None` and `deletion.confirmation` re-verifies the token. If the token expired in that instant, `_deletion` returns `not_found_or_unauthorized` without calling `_watch_fence`. Nothing about the committed deletion is disclosed.
- **How established:** **Reasoned** from `src/upms/daemon.py:1649-1663` and `src/upms/deletion.py:339-364`.
- **Smallest repair:** No change required unless fence wait is also wanted on an expired token after commit; in that case, check for a committed `deletion_barrier` row before failing `confirmation`.

---

## Answers to the 5 review questions

1. **Any reply that can still leave beside an open send?**
   Yes — **F-GP47H-01** (`restore.resolve` / `_deliver_reissue` and `logged._retry_pending` when a committed child's log entry cannot be read with `OSError`/`CopyUnavailable`) and **F-GP47H-02** (`logged._reply_entry` when a committed entry raises `rl.LogError`, e.g. `invalid_chain`). On ordinary first call, retry, owner controls (`_logged_control` passes `watch_fence=True`), `OSError` on `log.entry` inside `logged.run`, and a commit landing between choosing a refusal and recording it, the fence wait runs as intended.

2. **`_still_true` and `release.RetryReply`: loop, double accounting, or weaker right check?**
   - **Loop:** No. `RetryReply` is raised only when `row is None` at selection time and `landed` is `committed` with matching `request_digest` at accounting time (`src/upms/logged.py:470-473`). A committed idempotency row is permanent, so on re-dispatch `row` is non-`None` and `landed` is skipped. A different request under the same `request_id` fails the digest check (reproduced in Probe 3b). No other `except` handler swallows `RetryReply` before `Connection._dispatch` (`src/upms/daemon.py:819`), and `args` are not mutated before re-dispatch on the affected operations.
   - **Double accounting:** No. `release.account` runs `validate(txn)` before `_release_row(...)` inside the same database transaction (`src/upms/release.py:568-571`), so raising `RetryReply` rolls back without inserting a size-only entry.
   - **Weaker right check:** No. `_still_true` adds a second `_authorize_reply` check inside the accounting transaction. When that fails, it discloses nothing and becomes bare `release_unavailable` (see **F-GP47H-03**).

3. **Does Amendment 14 allow `request_id`, `outcome`, and `result_available:false` on `recovery_log_unavailable` and on a damaged deletion result record (`deletion_receipt = NULL`)?**
   **Yes — the lead's reading is right.**
   In `scratch/UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md`:
   - Line 61 ("The refusal") says: *"A decided-result delivery refusal instead carries `result_available:false`, the authorized request ID and the independently proved outcome when disclosable. For a surviving unsealed deletion result, only the two authorized original result fields may accompany those delivery details. Add no pending pair."*
   - Lines 67–69 ("A result that cannot be sealed or opened") distinguish *"the two authorized original result fields, the `deletion_id` and the `status` of §14.1"* from *"the delivery details above"*, then say: *"Verify the authenticated entry and committed outcome against the surviving binding and result identity before deriving either field. ... If the proof is unavailable or disagrees, use the applicable refusal and disclose no derived fields."*
   - "either field" / "derived fields" refers to `deletion_id` and `status`, not to the three delivery details (line 183 confirms the same distinction).
   - In both `test_W66_missing_marker_before_first_delivery_cannot_acknowledge` (`tests/test_p47.py:157-159`) and `test_RP47_lost_marker_on_retry_is_not_deleted_content` (`tests/test_p47.py:61-65`), the authenticated log entry, durable commit decision, and canonical idempotency row are intact and agree (`result_ref`, `outcome`, `canonical_position`), and only `canonical.result_record.deletion_receipt` is `NULL`. The code returns `result_available: false`, `request_id`, and `outcome: "committed"` with **no** `deletion_id` or `status` (reproduced in Probe 4). When the log entry itself is missing or disagrees (`tests/test_p47.py:125-142`, `tests/test_logged.py:565` `entry` subtest), it still returns bare `{"error": "recovery_log_unavailable"}`.

4. **Disable of the replica with `retry_replica()` in `finish`:**
   - **Recovery kit confirmation:** Unchanged in order relative to `if confirming: self._kit_public = None` (see pre-existing **F-GP47H-04**).
   - **Repeated request:** Same behavior — on retry with the same `request_id`, `_stored` returns the committed result and `finish` runs `inst.retry_replica()` again if `startup_replay` is still `True`.
   - **Disable while the log is away:** If only the **off-site** copy is away, `_switch_replica` disables `replica.active` and clears `log.offsite = None`, so `log.pending` becomes `[]` and `finish` completes locally. If the **local** log fails in `finish` (or payload recovery raises `payload_io`), the refusal now passes through `_reply_errors` and includes `result_available: false`, `request_id`, and `outcome: "committed"` whenever the entry, decision, and row are readable and agree, or stays bare `recovery_log_unavailable` if the entry itself cannot be read. No lock-order change (`_operation_lock()` is already released before `finish` runs at `src/upms/logged.py:240`).

5. **Do the `p47g_` and `p47h_` planted faults fail for the reason they name?**
   By reading `tests/review_mutants.py:16110-16141` and the paired tests in `tests/test_p47.py`, `tests/test_logged.py`, and `tests/test_replica.py` (**not executed** — no PostgreSQL or test runtime in this export):
   - `p47g_dependency_reply_ignores_barrier_commit`: **yes** — removes `_still_true` in `_reply_errors`, so `test_W66_a_dependency_refusal_is_chosen_again_after_the_barrier_commit` receives `payload_unavailable{pending: true}` instead of `barrier_deadline_failed`.
   - `p47h_named_commit_skips_the_fence`: **yes** — skips `_reply_fence` in `_reply_errors`, so `test_W66_a_commit_found_by_the_refusal_waits_for_its_senders` receives `payload_unavailable{pending: true}` instead of `barrier_deadline_failed`.
   - `p47h_unreadable_entry_skips_the_fence`: **yes** — removes both the `or row is not None` guard in `_watch_fence` and the unconditional `_reply_fence` in `_reply_errors` so `test_W66_an_unreadable_log_entry_does_not_open_the_fence` receives `recovery_log_unavailable` instead of `barrier_deadline_failed`. (Note: because both places defend the same invariant, mutating either one alone would still pass that test; the mutant intentionally removes both.)
   - `p47h_other_request_is_selected_for_ever`: **yes** — drops the digest comparison in `_still_true`, so `test_W66_another_request_under_the_same_identity_ends` loops to the test cap of 4 attempts.
   - `p47h_phase_outlives_the_right`: **yes** — removes `_authorize_reply` from `_still_true`, so `test_W66_a_phase_is_not_disclosed_after_the_right_is_withdrawn` discloses `request_id`.
   - `p47h_local_log_failure_hides_the_result`: **yes** — restores `and error.code in UNAVAILABLE` in `_reply_errors`, so `test_BK6_disable_names_its_result_when_the_local_log_fails` returns bare `recovery_log_unavailable`.
   - `p47g_disable_error_hides_the_result`: **yes** — moves `finish(result)` back outside `logged.run`, so `test_BK6_disable_reports_payload_recovery_io_as_payload_unavailable` drops `result_available`, `request_id`, and `outcome`.

---

## Scope, what I read, what I ran, and what I did not examine

- **Read:** `scratch/P47H.diff`, `scratch/review_probes.py`, relevant sections of `scratch/UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md`, `workplans/active/UPMS_Increment_16c_Boost_P47F_Claude_Review_2026-12-26.md`, `src/upms/logged.py` (full), `src/upms/daemon.py` (`_dispatch`, `_account_owner_refusals`, `retry_replica`, `_check_replica`, `op_restore_resolve`, `op_backup_config_set`, `_logged_control`, `_refusal`, `_lifecycle`, `_deletion`), `src/upms/delivery.py` (full), `src/upms/release.py` (`_internal`–`hold`, `commit`–`releases_covered`), `src/upms/restore.py:1500-1680`, `src/upms/deletion.py:334-364, 898-1045`, `src/upms/backup.py:465-580`, `src/upms/committer.py:778-808`, `src/upms/recovery_log.py:202-232, 504-552, 719-735`, `tests/test_p47.py:50-175`, `tests/test_logged.py:545-585, 725-760`, `tests/review_mutants.py:16105-16150`.
- **Ran:** One short stubbed Python 3.10 probe script exercising `LoggedOperations._retry_pending`, `_reply_entry`, `_still_true`, and `_reply_errors` directly (with `psycopg` and unrelated modules stubbed because no venv, `psycopg`, or PostgreSQL binaries are installed in this export). Outputs:
  - Probe 1 (`_retry_pending` with `entry=None`, `row=committed`, `watch_fence=True`): returned `None`, `cutoff_at` called `False`, `wait_for_senders` called `False`.
  - Probe 2 (`_reply_entry` with `log.entry` raising `LogError("invalid_chain")`): raised `LogError invalid_chain`.
  - Probe 3a (`_still_true` with `row=None`, matching committed digest): raised `RetryReply`.
  - Probe 3b (`_still_true` with `row=None`, mismatching committed digest, revoked auth): raised `{'error': 'forbidden'}`.
  - Probe 4 (`_reply_errors` on `recovery_log_unavailable` with agreeing entry, decision, row): raised `{'error': 'recovery_log_unavailable', 'result_available': False, 'request_id': 'req_child', 'outcome': 'committed'}`.
  - Probe 5 (`_reply_errors` on `recovery_log_unavailable` with `entry=None`, `row=committed`): called `cutoff_at` and `wait_for_senders`, raised `{'error': 'barrier_deadline_failed'}`.
  - Probe 6 (`_reply_errors` with `row=None`, `entry=None`, then row commits): attached `_validate_reply`; raised `RetryReply`.
- **Not examined / not run:** No test modules or suites, no mutant executions, no live PostgreSQL or Unix-socket replica tests, no `ops-draft/upms-luks.sh`, no files outside this disposable copy, and no Git history (none exists here). `restore.py` could not be imported under Python 3.10 without project dependencies, so **F-GP47H-01**'s `restore.resolve` / `_deliver_reissue` side is reasoned from source while its `_retry_pending` side was reproduced with stubs.

---

## Required closing answers

- **Material findings:** Yes — **F-GP47H-01** (High, `must`), **F-GP47H-02** (Medium, `must`), and limits **F-GP47H-03** to **F-GP47H-05** (Low, `limit`), all detailed above. No tools or agents were launched beyond local file reads, searches, and the stubbed Python probe reported above.
- **Realized results / gate evidence:** No test suite, live DB/socket run, or gate evidence was produced or executed. Only stubbed unit-level control-flow probes of `src/upms/logged.py` were run (listed above). **Null envelope:** Examined `logged.py` reply/fence/refusal/retry logic, `daemon.py` dispatch/refusal/disable/resolve/lifecycle/deletion callers, `restore.py` child reissue path, `delivery.py`/`release.py` accounting, `deletion.py` deferred-result marker logic, Amendment 14 refusal text, and the `p47g_`/`p47h_` mutant definitions. Materially unexamined: live PostgreSQL concurrency and locking, Unix-socket replica cut behavior, actual mutant execution, and all code paths outside the reply/fence/disable surface. Materiality basis: brief's criteria (owner data/privacy, true answer, ratified text, test's worth).
- **Variants evaluated:** None. Only the single delivered state (F101 as shown in `scratch/P47H.diff`) was reviewed; no candidate fixes or alternative variants were built or selected among.
- **Accepted authority tensions:** This review judged code against Amendment 14 (draft 11, D-226) and did not rely on D1 or D2 authority for any consequential judgment. No search for recorded tensions against D1/D2 authority was performed, and Git history and the broader repository's `workplans/active/` records outside `UPMS_Increment_16c_Boost_P47F_Claude_Review_2026-12-26.md` were not searched / unreachable in this disposable export. No tensions against Amendment 14 were found beyond the two code defects reported as **F-GP47H-01** and **F-GP47H-02**.
