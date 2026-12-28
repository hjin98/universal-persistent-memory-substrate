# Review: P39 and P29R3

SSDP 7.2.1, outside review by Gemini Helium.

- **Subject 1 (`scratch/P39.diff`):** **PASS with repairs**
- **Subject 2 (`scratch/P29R3.diff`):** **NO-PASS**

`P39` delivers the main repairs for F-B24-12, F-B29-01, F-B29-03, F-B29-05, F-P37R2-02 to -04 and -06, with two targeted repairs still needed before use (one outcome-leak/lost-`request_id` bug in `logged.py`, and one missing deletion status/identity in `restore.py`). `P29R3` closes the exact F-B30-01 trajectory, but leaves a sibling late-clock ordering in `release._wait` and does not close F-B30-02 at the cause because `_say("fenced")` remains on `Guard._watch`'s exit path with a check-then-block write.

---

## Subject 1: P39

### Summary against the brief's five questions

1. **Re-issued deletion beside another open entry (F-B24-12):** From wire to send (`release.hold`, `release._commit`, `release.begin_send`, `deletion.referenced_preview`, `deletion.preview_page`, `deletion.confirmation`, `logged.run`, `deletion.Operation.prepare`), the deletion preview is bound to a committed `disposition` with `choice == "reissue"`, to the owner's `(principal, actor_session)`, to `old_kind in CONFIRMED`, to `old_scope`, and to `reissue_request`. A later cancellation's preview (`operation = 'deletion_cancel'`) is excluded, another scope stays closed, another person or session is refused, and a second use hits `idempotency_conflict` / the stored row. One caveat remains for non-deletion reissues (`_reissued` does not check `actor_session` or arguments) and for the `preview_changed` deadlock already noted in the report; see **F-GP39-03**.
2. **Passing outage during replay or reissue (F-B29-01, F-P37R2-02):** `SERIOUS CHALLENGE` to D4 §14.4 step 3 stands pending owner ratification. Against the proposed sentence (*"A temporary key-store failure pauses replay or reissue without classifying the entry or its replacement as lost."*), `restore.py`'s `_raise_passing` matches it for `KmsUnavailable` (`payload_unavailable{reason: kms}`) and pauses for `recovery_log_unavailable` too, without containing the scope or calling the replacement lost. Missing keys (`ScopeKeyAbsent`), corrupt ciphertext (`InvalidTag`), and missing result records still take the existing containment/lost path. No duplicate apply occurs on retry because `_recreate_row` is idempotent and `replay` checks `log.resolved()` before deciding. One pre-existing `crypto.py` interaction and one unwrapped `CopyUnavailable` remain; see **F-GP39-04**.
3. **Publication of a replacement completed by a later request (F-B29-03, F-P37R2-03):** `_resolve_before` calls `publish_completed` after committing the decision, which calls `capture.publish_live` under `ops._lock` and **outside** `committer._commit_lock`. Because deletions also acquire `ops._lock`, no deletion can commit during `publish_live`, and any earlier deletion (by `revision_id` or `logical_id`) is already visible to `_live_payload`, so a deleted text is not published. Failures (`OSError`, `UpmsError`) leave the revision in `self.unpublished` and are retried by `_expire_staging` and on restart. `_publish_ref` checks `make_durable` first, so repeated publication is idempotent.
4. **Decision from the committed row, and phase in every answer (F-B29-05, F-P37R2-04):** `_resolve` now skips `open_result` when `row[0] == "committed"`, so a commit decision no longer waits for the receipt key. `replica_unavailable` carries `pending: true, request_id` before decision and `outcome` after (checked after digest and authorization in lines 474–478). `in_force` preserves `outcome` (and `deletion_id`/`status` in `daemon.py`) on `payload_unavailable`/`replica_unavailable` after the decision while leaving `barrier_deadline_failed` untouched. Two gaps remain: **F-GP39-01** in `logged.py:_stored`, and **F-GP39-02** in `restore.py:_finish_reissue`.
5. **Overview tests with a still clock (F-P37R2-06):** `HistoryAndVisibility.setUp` in `tests/test_lifecycle.py:121-124` patches `overview.time` with `SCAN_CLOCK` (`monotonic: 0.0`), the same helper used in `tests/test_overview.py`. None of the seven tests in `HistoryAndVisibility` (four of which call `get_overview`) test scan-deadline expiry; they test visibility, suppression, grant narrowing, and revision/control presentation. Each SQL statement still receives the full 200 ms `statement_timeout` (`overview.py:196`). Demands are unchanged.

### Findings for Subject 1

#### F-GP39-01 · must be repaired before use · Medium
- **Where:** `src/upms/logged.py:465-467`, `src/upms/logged.py:523`, `src/upms/logged.py:332-334`, `src/upms/logged.py:563`, `src/upms/logged.py:657`
- **Problem:** Two defects in `_stored`'s new pre-check:
  1. It runs `self._resolve(entry, request_id=None, receipt=False)` *before* comparing `request_digest` or running `handler.authorize`. If the row's outcome is `"void"` (or `"dispositioned"`) and the KMS is away, line 523 calls `open_outcome(conn, row[1], row[0])`, which raises `UpmsError("payload_unavailable", reason="kms", outcome="void")`. `_undecided` (line 334) passes `**e.fields` straight through, leaking `outcome: "void"` (along with `pending: true, request_id`) to a caller with different arguments or revoked authorization — bypassing the digest and authorization guards added right below at lines 474–478.
  2. Passing `request_id=None` into `_resolve` causes `_decide` (line 657) and `_after_commit` (line 563) to raise `recovery_log_unavailable{pending: true, request_id: None}` when the off-site log copy is away, dropping the caller's `request_id` (which the caller needs to retry and which line 489–490 preserves).
- **Concrete case:** Request `R1` commits a `void` canonical row at log position `P`, crashes before deciding `P`, and the KMS goes down. A caller sends `R1` with *different* arguments (or after losing rights). Before reaching `commit_bound`, `_stored` calls `_resolve`, which leaks `{"error": "payload_unavailable", "reason": "kms", "outcome": "void", "pending": true, "request_id": "R1"}`. Separately, if `R1` is committed in DB and undecided locally, a valid retry while the off-site log copy is down receives `request_id: null`.
- **How found:** Reasoned from code.
- **Smallest repair:** In `_stored`, check `bytes(row[0])` against `bytes.fromhex(binding["request_digest"])` before calling `_resolve` (raising `idempotency_conflict` on mismatch), strip `outcome` from `_undecided` unless the caller has been authorized, and preserve `request_id` on `recovery_log_unavailable` raised during `_resolve`.

#### F-GP39-02 · must be repaired before use · Medium
- **Where:** `src/upms/restore.py:1530-1534` (compare `src/upms/daemon.py:1481-1486`)
- **Problem:** `_finish_reissue` wraps both `deletion.finish` and `deletion.seal_pending_receipt` in `with in_force(outcome=result.outcome):`. When a reissued `deletion_barrier` hits `replica_unavailable` or `payload_unavailable` during `finish` or receipt sealing, the error omits `deletion_id` and `status` (`"requested"` before `finish`, `"serving_blocked"` after `finish`). That does not match `daemon.py:1481-1486` or the phase wording proposed in F-B29-05 (*"when a deletion's fence is clear but its receipt cannot be sealed, include its `deletion_id` and `status`"*).
- **Concrete case:** A reissued `deletion_barrier` commits, `deletion.finish` succeeds (blocking serving), and `seal_pending_receipt` hits `KmsUnavailable`. The owner receives `{error: "payload_unavailable", reason: "kms", outcome: "committed", resolution: "committed"}` with neither `deletion_id` nor `status: "serving_blocked"`.
- **How found:** Reasoned from code.
- **Smallest repair:** Mirror `daemon.py:1481-1486` in `_finish_reissue`: copy `receipt = dict(result.result)`, run `deletion.finish` inside `with in_force(**receipt):`, update `receipt["status"] = "serving_blocked"`, and run `deletion.seal_pending_receipt` inside `with in_force(**receipt):`.

#### F-GP39-03 · a limit to state in the README · Medium
- **Where:** `src/upms/logged.py:565-577`, `src/upms/logged.py:229-230`
- **Problem:** For non-deletion reissues, `_reissued` checks only `(reissue_request, principal, old_kind, old_scope)`. It does not bind `actor_session` or the old entry's arguments. Because agent sessions share the owner's `principal`, a session that somehow obtained an unused `reissue_request` before the new entry reached the local log could pass one different change of the same kind and scope past the open entry. (Also already noted in P39's report: a reissued deletion that ends in `preview_changed` carries `reissue_request` in the fresh preview's `selection`, so its confirmation token targets a used-up request ID; and a reissued `deletion_schedule` stays unreadable by `deletion_status` / uncancellable while the scope remains closed.)
- **How found:** Reasoned from code.
- **Smallest repair:** Document these limits in `src/upms/README.md` I-50, or bind `actor_session` (and target/argument digest) in `_reissued`.

#### F-GP39-04 · a limit to state in the README · Low
- **Where:** `src/upms/crypto.py:124-128`, `src/upms/crypto.py:252-261`, `src/upms/restore.py:272-277`, `src/upms/restore.py:1058`, `src/upms/restore.py:1072-1077`
- **Problem:** Pre-existing code in `LocalKeyStore._decoded` and `_scope_key` maps a permanently malformed key value (bad hex or wrong byte length) to `KmsUnavailable` (`payload_unavailable{reason: kms}`). Combined with `_raise_passing`, a permanently damaged scope key pauses replay or reissue forever instead of containing the scope or reporting the key damaged. Separately, `restore.py:1058` lets raw `rl.CopyUnavailable` escape `replay` instead of raising `UpmsError("recovery_log_unavailable", pending=True, request_id=None)` like lines 1084 and 1104.
- **How found:** Reasoned from code.
- **Smallest repair:** Leave the key-slot check to the F-B29-02 fix in `crypto.py` and note the interaction in `src/upms/README.md` I-50/I-51. Catch `rl.CopyUnavailable` at `restore.py:1058` and raise `UpmsError("recovery_log_unavailable", pending=True, request_id=None)`.

#### F-GP39-05 · a wish · Low
- **Where:** `src/upms/lifecycle.py:548-552`, `src/upms/restore.py:1469-1474`
- **Problem:** (a) `retry_publication` swallows `(OSError, UpmsError)` silently with no log line (unlike `staging_cleanup_failed` at `daemon.py:2453`). (b) As P39's report notes, if a staged replacement disappears between `restore_resolution`'s `prepare` and `_reissue`, `_resolve_serialized` emits `disposition: "set_aside"` together with `resolution: "committed"`, contradicting itself.
- **How found:** Reasoned from code.
- **Smallest repair:** Log the exception type in `retry_publication` without content or paths; omit `disposition` when adding `resolution="committed"` in `_resolve_serialized`.

---

## Subject 2: P29R3

### Assessment

- **F-B30-01:** The exact F-B30-01 trajectory is fixed by the re-read of `blocked` at `src/upms/release.py:742-743`, so a right that ended in time while `settle_exited` ran across the deadline is now seen as clear before the final verdict is written. However, one sibling late-clock ordering remains in `_wait` (**F-GP39-06**).
- **F-B30-02:** Not closed at the cause. `_say("fenced")` avoids failing on an already-closed or already-full stderr pipe, but stays on `Guard._watch`'s exit path with a check-then-blocking-write and no `finally:` (**F-GP39-07**). The new test also tests `Guard._watch` alone, not alongside `Custody` waiting in a reply.

### Findings for Subject 2

#### F-GP39-06 · must be repaired before use · Medium
- **Where:** `src/upms/release.py:724`, `729`, `734`, `743`, `746-749` (and `src/upms/committer.py:448-452`)
- **Problem:** `_wait` does not record the monotonic time when `_blocking` actually returned `False`. Instead, line 747 calls `time.monotonic() <= deadline` later. If `_wait` observes `blocked == False` before `deadline` and is then preempted past `deadline` before line 747, it falls back to `all(committer.right_ends.get(right, math.inf) <= deadline ...)`. Whenever `right_ends` lacks the right or holds a timestamp past `deadline` (for example, `end_send` committed in PostgreSQL before `deadline` but was paused before `committer.py:449` recorded `now = time.monotonic()`, or ended in another process/before a restart), `_wait` writes a durable `"failed"` verdict for a barrier it already observed clear in time.
- **Concrete case:** Right `R` commits `end_send` at `deadline - 0.02`. `_wait` sees `blocked == False` at `deadline - 0.01`, is preempted until `deadline + 0.02`, and `end_send`'s thread reaches `committer.py:449` at `deadline + 0.01` (or ran before a restart so `right_ends` is empty). Line 747 evaluates `time.monotonic() <= deadline` as `False` and `right_ends[R] <= deadline` as `False`, so line 751 records `"failed"`.
- **How found:** Reasoned from code.
- **Smallest repair:** Capture `checked_at = time.monotonic()` right after each `_blocking(...)` call (or `cleared_at` when `blocked` becomes `False`) and check `checked_at <= deadline` at line 747 instead of re-reading `time.monotonic()`.

#### F-GP39-07 · must be repaired before use · High
- **Where:** `src/upms/worker.py:59-72`, `src/upms/worker.py:142-145` (and note `src/upms/worker.py:79-82`)
- **Problem:** Amendment 8 §5.4 requires the worker to stop unconditionally at session loss. `Guard._watch` still runs `_say("fenced")` before `os._exit(FENCED_EXIT)`:
  1. `_say` does `ready.poll(0)` and then a **blocking** `os.write(log, ...)`. If another writer sharing the pipe (such as the parent's `write_lines` thread at `worker.py:938-941`) fills the pipe between `poll(0)` and `os.write`, `os.write` blocks until drained. On a regular file descriptor, `poll(0)` always returns `POLLOUT`, so a stalled filesystem blocks `os.write` indefinitely.
  2. `os._exit(FENCED_EXIT)` is not inside `finally:`, and `_say` catches only `except Exception:`, so any `BaseException` raised in `_say` (for instance from a non-file `sys.stderr`'s `print`) skips `os._exit(FENCED_EXIT)`.
  3. The same check-then-blocking-write pattern exists in `_end` (`src/upms/worker.py:81-82`) for fd `2`, and `_note` (`worker.py:79-80`) is a blocking pipe write (though `_end` does wrap both in `finally: os._exit(REVOKED_EXIT)`).
- **Concrete case:** Session loss occurs while `Custody` waits in a reply; `Guard._watch` calls `_say("fenced")`, `poll(0)` returns `POLLOUT`, the parent's `write_lines` thread fills the last pipe buffer slot before `os.write`, and `Guard._watch` blocks instead of calling `os._exit(FENCED_EXIT)`.
- **How found:** **Reproduced** the blocking race and regular-file `POLLOUT` with a Python probe (both below).
- **Smallest repair:** Remove `_say("fenced")` from `Guard._watch` and call `os._exit(FENCED_EXIT)` unconditionally, matching `Custody._watch` at `worker.py:363`. (Also consider dropping the fd-2 fallback write in `_end`.)

#### F-GP39-08 · a wish · Low
- **Where:** `src/upms/worker.py:126-127`, `src/upms/worker.py:136-137`
- **Problem:** In `Guard._watch`, `suppress(psycopg.Error)` leaves `ended.register(self._conn.fileno(), select.POLLIN)` exposed to `ValueError`/`OSError` if a closed fd sentinel ever appears before registration (killing `_watch` on entry). In `Guard.admit`, an exception from `self._conn.close()` after `self.lost = True` would mask `Fenced(self._closing)`.
- **How found:** Reasoned from code.
- **Smallest repair:** Use `suppress(psycopg.Error, OSError, ValueError)` at line 136 and `suppress(Exception)` around `self._conn.close()` at line 127.

### Code that can go

- `_say("fenced")` in `Guard._watch` (`src/upms/worker.py:144`).
- Optionally the `elif select.select([], [2], [], 0)[1]: os.write(2, ...)` fallback in `_end` (`src/upms/worker.py:81-82`).

---

## Files read, probes run, and what was not examined

- **Files read:** `scratch/P39.diff`, `scratch/P29R3.diff`, `workplans/active/UPMS_Increment_16c_Boost_P39_Report_2026-12-25.md`, `workplans/active/UPMS_Increment_16c_Boost_P37R2_Sol_Review_2026-12-25.md`, targeted excerpts of `workplans/active/UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md`, `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md`, `UPMS_Owner_Ratification_D4_0_85_Amendment_9_2026-12-25.md`, `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md`, `history/SEMANTIC_EVOLUTION.md`; source files `src/upms/logged.py`, `src/upms/release.py`, `src/upms/worker.py`, `src/upms/restore.py`, `src/upms/capture.py`, `src/upms/lifecycle.py`, `src/upms/daemon.py`, `src/upms/delivery.py`, `src/upms/deletion.py`, `src/upms/committer.py`, `src/upms/crypto.py`, `src/upms/reads.py`, `src/upms/cli.py`, `src/upms/overview.py` (searched), `src/upms/README.md` (via diff); tests `tests/test_lifecycle.py`, `tests/test_worker_leases_db.py`, `tests/test_overview.py` (searched), plus all test changes inside `scratch/P39.diff` and `scratch/P29R3.diff`.
- **Probes run:**
  1. Pipe `POLLOUT` probe on Linux with 5 bytes free (confirmed `poll(0)` and `select` return empty when less than one pipe buffer slot is free; write finished immediately once empty).
  2. `_say` check-then-write race probe: `poll(0)` returned `POLLOUT`, another writer filled the pipe, then `os.write(w, b"upms-worker: fenced\n")` blocked (`blocked = True`) until drained (`unblocked = True`). Regular-file `poll(0)` returned `[(fd, POLLOUT)]`.
  3. Line-number verification script against `src/upms/release.py`, `logged.py`, `restore.py`, `worker.py`, and `daemon.py`.
- **Not examined:** No test modules or suites were run (as instructed). No PostgreSQL, Unix socket, live standby, KMS, or filesystem-fault runs. Did not inspect F-B29-02, -04, -06, or -09 (being repaired elsewhere). Did not check `ops-draft/upms-luks.sh` or anything outside this disposable directory.

---

## Required closing answers

- **Material findings (including from tools/agents):** F-GP39-01 through F-GP39-08 above. F-GP39-07's pipe check-then-block race and regular-file `POLLOUT` were reproduced by Python probes; all other findings were reasoned from the source. No agents were launched.
- **Realized results / null envelope:** This review did not run test suites, benchmarks, or prepare gate evidence; it ran only three small isolated Python probes (pipe/file `poll(0)` semantics and line-number checks). Examined: the two diffs, cited source paths, and prior review/amendment excerpts listed above. Not examined: live databases, Unix sockets, real standby/KMS/disk outages, owner data, or full test-suite coverage.
- **Variants evaluated:** None. No code was modified and no variants were compared.
- **Accepted authority / recorded tensions:** Searched `history/SEMANTIC_EVOLUTION.md`, `UPMS_Owner_Ratification_D4_0_85_Amendment_9_2026-12-25.md`, `UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md`, and `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` for `F-W26-01`, `SC-16C8C-01`, `F-A4-14`, `F-D122-01`, `F-D207-R3-01`, and `SC-D205-R3-01`, and checked the `P37R2` and `P36R2` review summaries. Found `D-209` settling `SC-16C8C-01`, `D-220` routing `F-W26-01` to D1 (open), and the existing `SERIOUS CHALLENGE` from F-B29-01 against D4 §14.4 step 3 (still awaiting owner ratification). Could not reach other branches, Git history, or external records because this is a disposable export without Git.
