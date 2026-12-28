Governing SSDP version: 7.2.1.

# Review of the gate after a restore (P35S)

**Verdict: NO-PASS.**

Three `must` findings remain: `capture_turn` leaks secondary readiness before authorization checks and returns an inconsistent error when the snapshot is stale (`F-GP35S-01`); `Instance.start()` can crash on an `OSError` from the mirror now that `purge.py` checks availability outside `if verify():` (`F-GP35S-02`); and W-39 / F-B42-08 is still missing the pre-entry correction cut and real exemption handlers (`F-GP35S-08`). The core gate design — separate `gate` state, exact-cut proof persisted in `restore_state.proved_secondary` before opening, observation outside request handling, migration 0046, and `RETRIEVAL_FORM = 1` on retrieval continuation tokens — is sound.

## Answers to the brief's seven questions

1. **Prior findings:**
   - **F-B46-01 (repaired):** `get_context` and `search` issue `r: 1` (`tokens.RETRIEVAL_FORM`) on retrieval pages and reject older forms with `position_unsatisfied{reason: token}`. Source-only walks (`w`) skip retrieval and require no `r`. Minor hardening noted in `F-GP35S-07`.
   - **F-B42-01, F-B46-02 (repaired with limits):** The gate opens only after one round proves the full log copy, a standby at exactly the canonical head, ready keys, and a healthy mirror, and rechecks `now == head`, `current[:2] == frontier[:2]`, `same_generation()`, and `proof.binding == self.replica.binding()` under `_commit_lock` before writing `proved_secondary` and clearing `gate`. Limits: clock rollback (`F-GP35S-04`) and post-`look()` mirror file loss (`F-GP35S-06`).
   - **F-B42-02, F-B46-03 (repaired):** `gate` is separate from `startup_replay`, persisted to `upms_meta.restore_state.proved_secondary` before opening, and skipped after a committed disable or when the replica was off at the restore (`awaiting_proof`). Both `backup_inventory` forms pass while `gated` is true (`daemon.py:800`).
   - **F-B42-03, F-B46-04 (mostly repaired):** Refusals no longer touch any remote service; they read the in-memory `Seen` snapshot (`SEEN_SECONDS = 30.0`). However, the retry thread still calls `observe()` twice on every healthy gated round and holds `_replica_retry_lock` across full log reads and 5 s deadlines (`F-GP35S-03`).
   - **F-B42-12, F-B46-05 (mostly repaired):** Agent tool calls and `capture_turn` go through size-only accounting (`_gate_refusal` → `_refusal`) and return `release_unavailable` when `seen` is absent/stale or lacks standby/keys. See `F-GP35S-01` for two defects in that path.
   - **F-B42-04, F-B46-06 (rightly left to text):** A9 defines no distinct reason for a silent/behind standby or an incomplete/absent mirror. Keeping `replacement_standby_required` and marking it as a reading in `I-159` pending a D4 owner decision is right.
   - **F-B42-08 (partially repaired):** See `F-GP35S-08`.

2. **Can the gate open on something not proved?**
   - Recorded outage between proof and opening: caught by `_record_mirror` returning `False` (`daemon.py:454`), **except** on a backward wall-clock jump (`F-GP35S-04`). Short unrecorded outages remain outside visibility (report Limit 2).
   - Commit or new log entry between proof and opening: caught by `covers_cut()` (`now == head` and `current[:2] == frontier[:2]`; an uncertain local append makes `log.frontier` `None`).
   - Another replacement between proof and opening: caught by `same_generation()` and `proof.binding == self.replica.binding()`. `binding()` excludes `user`, `sslmode`, `service`, and `target_session_attrs` (`F-GP35S-06`), and cannot distinguish a different server at the same address (report Limit 3).
   - Proof of an earlier restore: `awaiting_proof()` selects the latest `restore_state` row (`NOT EXISTS (... n.started_at > s.started_at)`) and checks `proved_secondary IS DISTINCT FROM binding` on that row, so a later restore starts gated.
   - Restart between storing and opening: `UPDATE upms_meta.restore_state SET proved_secondary = %s` commits with `SET LOCAL synchronous_commit = local` (`daemon.py:542-545`) before `gate = None` (`daemon.py:546`). A restart after commit sees `proved_secondary == binding` and follows §14.2. If the primary fails over before that local-only write replicates, the promoted standby stays gated (safe).
   - Mirror losing a file: before opening (between `look()` at `daemon.py:516` and `gate = None` at `daemon.py:546`), `daemon.py:538` only calls `secondary.check_available()`, not per-file verification (`F-GP35S-06`). After opening, loss is governed by §14.3, not A9.

3. **Can it stay closed forever when all parts are present?**
   - Apart from the stated no-mirror limit (where `binding` is `None`, the gate never opens, and the owner sees `replica_unavailable{reason: "replacement_standby_required"}` even though the standby is present), I found no deterministic permanent deadlock. Background threads (`_maintenance`, `_purge_deletions`, `_replica_backups`, `_detect_deferred_languages`, `_embed_labels`) run while gated; a continuous stream of background commits faster than `mirror.current()` could defer opening round by round, which grows more likely on a large mirror.

4. **Do refusals follow the text?**
   - Owner: receives `replica_unavailable` with the first unproved reason (`log_copy_unavailable`, `replacement_standby_required`, `secondary_kms_unavailable`) or no reason when `seen` is absent/stale or for another replacement.
   - `initialize` (no session): `self.session_id` is `None`, so `_gate_refusal` raises the error directly and `mcp.py:350-352` emits JSON-RPC error `-32000` with `message: "replica_unavailable"` and `data.reason` when present; no session is granted.
   - Agents (with session): go through `_refusal` with size-only accounting (`canonical.release`). When accounting cannot commit, MCP turns the error into `release_unavailable` (`mcp.py:386-389`).
   - `capture_turn` and callers without rights: **defect** — see `F-GP35S-01`.

5. **Migration 0046 and compatibility:**
   - `0046_secondary_proof.sql` adds nullable `text` column `upms_meta.restore_state.proved_secondary` under `upms_owner`. Its SHA-256 (`f4c1c2bf0fa598300d93c6234f8bc5e973a57a235e3bc78b627d41f8959c2c60`) matches `migrate.ONE_TRANSACTION[46]` and the last entry of `db/recorded_schema.json["steps"]`, and the recorded column hash equals `upms_meta.restore_state.proof` (`96a46a871306f91621cf99b5b0e3d117464aa62b372eb520aa954fedeb844dd7`).
   - `UPGRADE_FROM` (`db/migrate.py:159-160`) adds `_BASE | {41, 43, 44, 45}` while keeping `{40, 45}`, `{40, 41, 43, 45}`, `{40, 46}`, and `{44, 46}` rejected. Matches the intended extension of D4 §5.4's table; the Amendment 8 table text itself still needs the row for "every step up to 45" (`F-GP35S-09`).
   - `upgrade_in_place.changed_tables` reads only the pre-step column list, so existing rows pass point 4 with the new column NULL. `tests/upgrade_child.py:earlier_columns` strips only trailing `\t\N` from `COPY upms_meta.restore_state (... proved_secondary) FROM stdin;` lines, keeping any non-null value as a mismatch.
   - `_SOURCE_STAGE_BUILD_VERSION = 46` (`restore.py:108`) matches `CODE_VERSION = 46` and keeps `_SOURCE_STAGE_VERSION = 44`. Restoring an archive from 45 or earlier calls `migrate.migrate(admin_conninfo)` and leaves `proved_secondary` NULL.

6. **Page tokens (`get_context` and `search`):**
   - Valid new tokens cannot be refused: `overview.py:1134` sets `r = tokens.RETRIEVAL_FORM` (`1`) on every non-source-walk `get_context` continuation; `walk()` (`overview.py:1054`) sets `w`, so `page.source_offset is not None` bypasses the `r` check and never invokes `search.context_hits` (`overview.py:774`). `search.py:2967` sets `r = 1` on every same-window token (`"f" in extra`).
   - Old same-window `search` tokens (carrying `f` without `r`) and old `get_context` retrieval tokens (including no-hit pages and normalized `query_vector_unavailable`) are rejected with `position_unsatisfied{reason: token}`. Minor hardening in `search.py:2097`: see `F-GP35S-07`.

7. **Merge check (`purge.py`, `daemon.py`, `overview.py`, `restore.py`):**
   - `_expire_staging` (`daemon.py:2707-2717`) cleanly separates `recheck_repairs()` from `expire_uncommitted`/`expire_stages` with per-item fault isolation.
   - `op_backup_config_set` (`daemon.py:1186-1203`) clears `self._kit_public` inside `finish(result)` without doubling it (one leftover case in `F-GP35S-09`).
   - `overview.py` shows nothing lost or doubled.
   - `purge.py:399` moved `secondary.check_available()` outside `_commit_lock` and outside `if verify():`, which creates the startup `OSError` exposure in `F-GP35S-02`.
   - `restore.py:1554-1567` (`_reissue_entry`) has a `None.body` risk in its error-path fallback (`F-GP35S-05`).
   - `daemon.py:474-477` + `518-520` double-runs `observe()` on healthy gated rounds (`F-GP35S-03`).

---

## Findings

### F-GP35S-01 · Medium · must
**Where:** `src/upms/daemon.py:1401-1411` (`_gate_refusal`), `src/upms/daemon.py:1271-1305` (`op_capture_turn`), `src/upms/daemon.py:1393-1395` (`_refusal`).
**Problem:** Two defects in the `capture_turn` gate-refusal path:
1. `_gate_refusal` checks `seen = replica.current(); if seen is None or not (seen.standby and seen.keys): raise UpmsError("release_unavailable")` **before** calling `op_capture_turn(args, refused=error)`. `op_capture_turn` checks `capture_adapter_principal`, allowed arguments, `is_id(session_id)`, `source_message_id`, and `declaration_speaker`. When standby or keys are down (or `seen` is absent/stale), a caller with the `capture` transmitter credential that is not `capture_adapter_principal` — or sends malformed arguments — receives `release_unavailable` instead of `forbidden`, `not_found_or_unauthorized`, or `capture_rejected`, disclosing whether `seen.standby and seen.keys` is true.
2. When `seen.standby and seen.keys` is stale-true and `release.account` fails on a live standby/keys/mirror outage with `UpmsError("replica_unavailable")`, `_refusal` re-raises it unchanged because `validate` is `None`. `mcp.py:386-389` maps that to `release_unavailable` for MCP tool calls, but `capture_turn` calls `upmsd` directly and receives `{"id": rid, "error": "replica_unavailable"}` instead of `release_unavailable`.
**How seen:** Reasoned by tracing `_gate_refusal` → `op_capture_turn` → `_refusal` → `delivery.acknowledge` → `release.account` (not reproduced on a live DB).
**Shortest repair:** Move the `seen.standby and seen.keys` check into `op_capture_turn` after its authorization and argument checks (keeping it at `_gate_refusal` for agent calls), and in `_gate_refusal`/`op_capture_turn` catch `UpmsError` from the accounting call when `refused is not None` and raise `UpmsError("release_unavailable")` (preserving `release_revoked` if applicable). Note: `release.account` already checks session ownership via `require_local` (`release.py:567`).

### F-GP35S-02 · Medium · must
**Where:** `src/upms/daemon.py:391-397` (`Instance.start`), `src/upms/purge.py:399` (`resynchronized`), `src/upms/daemon.py:538` (`_check_replica`).
**Problem:** Moving `secondary.check_available()` outside `if verify():` in `purge.py:399` lets an `OSError` escape `resynchronized()` even when `verify()` is `False` (and `daemon.py:538` also calls `secondary.check_available()` unguarded). The background thread `_retry_replica` catches `OSError` (`daemon.py:2724`), but `Instance.start()` (`daemon.py:391-397`) catches only `(CopyUnavailable, crypto.KmsUnavailable)` and `UpmsError("replica_unavailable" | "recovery_log_unavailable")`. A mirror `OSError` during startup crashes `upmsd` instead of starting gated.
**How seen:** Reasoned from `purge.py:399`, `daemon.py:538`, and `daemon.py:391-397`.
**Shortest repair:** Catch `OSError` (and `ObjectUnavailable` if raised by a store implementation) in `daemon.py:391-397` when `self.replica.active`, or convert `OSError` from `secondary.check_available()` to `return False` in `resynchronized()` and `_check_replica()`.

### F-GP35S-08 · Medium · must
**Where:** `tests/test_restore_assembly.py` (`RestoredGate`, `test_W39_the_five_operations_answer_and_an_unproven_restore_admits_no_switch`, `TerminalPromotion`).
**Problem:** F-B42-08 / W-39 is still incomplete:
1. `RestoredGate` uses an in-process `FileLogService` and inserts a synthetic `restore_record`/`restore_state` row rather than running over a real Unix-socket `LogServer` and a real restore.
2. After the gate opens, `RestoredGate` checks only the post-entry correction cut (`pending: True, request_id`); it does not test the D-226 pre-entry cut (no authenticated operation entry → `recovery_log_unavailable` with neither `pending` nor `request_id`).
3. `test_W39_the_five_operations_answer_and_an_unproven_restore_admits_no_switch` still replaces handlers with `lambda *_: "answered"`.
4. The Unix-socket tests (`TerminalPromotion` and peers) were not run in the sandbox.
**How seen:** Read `scratch/1-p35s.diff` and `tests/test_restore_assembly.py`.
**Shortest repair:** Add the pre-entry D-226 correction cut in `RestoredGate`, run at least the real exemption handlers in the exemption test, and have the lead execute the Unix-socket W-39 tests outside the sandbox.

### F-GP35S-03 · Low · limit
**Where:** `src/upms/daemon.py:474-477`, `src/upms/daemon.py:518-520`, `src/upms/replica.py:181-198`.
**Problem:** On every healthy gated round, `_check_replica` calls `self.replica.observe()` in the `finally:` block after `retry_replica()` and then calls it a second time at line 519 (`mirror=True`). Each call runs `log.flush_pending()`, downloads and authenticates the entire remote log (`self.log_copy.frames()`), and reads and authenticates the entire local log (`log.entries()`), while holding `_replica_retry_lock`. When the log copy is down with pending entries, `retry_replica()` can also wait in `flush_pending()` and `reconcile_offsite()` before `finally:` waits again in `flush_pending()`.
**How seen:** Reasoned from `daemon.py:470-520`, `logged.py:648-657`, and `replica.py:181-198`.
**Shortest repair:** Skip the `finally:` `observe()` when `retry_replica()` succeeded and `healthy` is about to call `observe(..., mirror=True)` (or pass the `mirror` flag into a single call), and consider checking `log_copy` with a bounded/non-overlapping timeout if a large log can exceed `SEEN_SECONDS`.

### F-GP35S-04 · Low · limit
**Where:** `src/upms/daemon.py:446-459` (`_record_mirror`), `src/upms/daemon.py:541-546`.
**Problem:** `_record_mirror` orders entries with wall-clock `datetime.now(timezone.utc)` and clears `_mirror_history` if the clock steps backwards (`self._mirror_history[-1][0] > at`). If `log.on_copy_failure()` recorded an outage during a proof round and the clock then steps back before `observe(checked)` at line 541, the outage entry is cleared, `last` becomes `None`, `_record_mirror` returns `True`, and the gate can open on a round that had a recorded outage.
**How seen:** Reasoned from `daemon.py:446-459` and `541-546`.
**Shortest repair:** Guard the proof-opening check with a monotonic outage sequence counter (incremented on every `seen is None` / `not seen[-1]` call) instead of relying solely on wall-clock history.

### F-GP35S-05 · Low · limit
**Where:** `src/upms/restore.py:1554-1567` (`_reissue_entry`).
**Problem:** In the `except (UpmsError, rl.LogError):` fallback, `ops.log.entry(position).body` and `ops.log.entry(...).body` are called inside `suppress(OSError, rl.CopyUnavailable, rl.LogError)`. Because `RecoveryLog.entry()` returns `None` when the position is outside `_offsets` (`recovery_log.py:521-522`), a missing entry raises `AttributeError`, masking the original `UpmsError`/`LogError`.
**How seen:** Reasoned from `restore.py:1554-1567` and `recovery_log.py:521-522`.
**Shortest repair:** Guard `parent is not None` and `old is not None` before accessing `.body`.

### F-GP35S-06 · Low · limit
**Where:** `src/upms/daemon.py:538`, `src/upms/replica.py:159-165` (`binding`).
**Problem:**
1. Between `look()` (`mirror.current` at `daemon.py:516`) and opening (`daemon.py:546`), line 538 calls only `secondary.check_available()`, which does not detect a single deleted payload file.
2. `Core.binding()` hashes only `host`, `hostaddr`, `port`, and `dbname` from `standby.conninfo` (plus `log_copy.path`, `secondary_kms._path`, `mirror.root`), omitting `user`, `sslmode`, `service`, and `target_session_attrs`. (Same-address server replacement is already disclosed as report Limit 3.)
**How seen:** Reasoned from `daemon.py:516-546` and `replica.py:159-165`.
**Shortest repair:** Document the narrow post-`look()` file-loss window alongside report Limit 2; include any identity-bearing `conninfo` options if used in deployments.

### F-GP35S-07 · Low · limit
**Where:** `src/upms/search.py:2097`, `src/upms/search.py:2112`.
**Problem:** `search.py:2097` checks `"f" in page and page.get("r") != tokens.RETRIEVAL_FORM`, while line 2112 reads `replay = page.get("v")` unconditionally. Current issuers write `v` only when `f` is present (`search.py:2964-2970`), so this is not exploitable for current tokens, but checking `("f" in page or "v" in page)` closes any hypothetical `v`-without-`f` token.
**How seen:** Reasoned from `search.py:2097, 2112, 2964-2970`.
**Shortest repair:** Change `"f" in page` to `("f" in page or "v" in page)`.

### F-GP35S-09 · Low · wish
**Where:** `tests/upgrade_child.py:7`, `src/upms/daemon.py:1187`, D4 §5.4 (Amendment 8).
**Problem:**
- `tests/upgrade_child.py:7` docstring still says `step 46` after being updated to `47`.
- `op_backup_config_set` (`daemon.py:1187`) clears `self._kit_public` inside `finish()`, which does not run if `backup_config` committed and the decision append failed; on retry, `confirming` is `False` so `_kit_public` stays set for the session.
- D4 §5.4 Amendment 8's table text still omits the row for "every step up to 45" (already noted in the P35S report).
**How seen:** Read the listed files.
**Shortest repair:** Update the docstring, clear `_kit_public` on retry once `outcome == "committed"` is observed, and add the §5.4 table row in the next specification revision.

---

## Files read, commands run, and what was not examined

- **Read:** `scratch/1-p35s.diff`; `workplans/active/UPMS_Increment_16c_Boost_P35S_Report_2026-12-26.md`; `UPMS_Increment_16c_Boost_P35_Sol_Review_2026-12-26.md`; `UPMS_Increment_16c_Boost_P35R_Sol_Review_2026-12-26.md`; `UPMS_Owner_Ratification_D4_0_85_Amendment_8_2026-12-25.md`; `UPMS_Owner_Ratification_D4_0_85_Amendment_9_2026-12-25.md`; `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` (lines 1–128); `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` (lines 120–260); `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (lines 667–860, 976–1040); `src/upms/replica.py`; `src/upms/daemon.py` (selected ranges covering startup, `_record_mirror`, `retry_replica`, `_check_replica`, `protection`, dispatch, `op_status`, `op_backup_inventory`, `op_backup_config_set`, `op_session_open`, `op_capture_direct`, `op_capture_turn`, `_refusal`, `_gate_refusal`, `_closed_refusal`, `OPERATIONS`, `hand_over`, `start_workers`, `_expire_staging`, `_retry_replica`, `_maintenance`, `_replica_backups`); `src/upms/mcp.py` (lines 260–400); `src/upms/purge.py` (lines 355–420); `src/upms/logged.py` (lines 230–310, 420–480, 515–600, 620–680, 920–1060); `src/upms/recovery_log.py` (lines 315–390, 420–735); `src/upms/replica_log.py`; `src/upms/mirror.py`; `src/upms/release.py` (lines 555–605); `src/upms/delivery.py` (lines 505–552); `src/upms/search.py` (lines 1615–1675, 2065–2120, 2545–2615, 2930–3050); `src/upms/overview.py` (lines 655–715, 765–820, 980–1190); `src/upms/restore.py` (lines 155–215, 980–1025, 1540–1590); `src/upms/upgrade_in_place.py` (lines 105–288); `src/upms/db/migrate.py` (lines 130–260); `src/upms/db/migrations/0046_secondary_proof.sql`; `src/upms/db/migrations/0003_restore.sql` (lines 90–125); `src/upms/db/serving.py`; `src/upms/README.md` (`I-159` and references); `tests/upgrade_child.py` (lines 1–105); `scratch/run-b53.sh`; leftover logs `scratch/logs/gate.txt`, `gate-short.txt`, `pages-upgrade-first.txt` (not cited as reviewer runs).
- **Ran:** Short read-only shell listings/greps and one stdlib `python3` probe verifying the SHA-256 of `0046_secondary_proof.sql` against `migrate.py` and `recorded_schema.json`, confirming `proved_secondary` matches `proof`'s column hash, and printing SHA-256 digests of the merged product files. A probe importing `upms.db.migrate` failed for missing `psycopg` in system `python3`; I did not invoke the external environment path outside this folder.
- **Not examined / coverage limits:** No test suites, PostgreSQL clusters, Unix-socket tests, or mutants were executed. The owner ratification record `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md`, Amendments 14–20 drafts, and evidence rows W-66 to W-68 are not present in this disposable export (only secondary references in earlier review reports exist), so direct textual verification against Amendment 14 and W-66 to W-68 was unreachable. `daemon.py`, `purge.py`, `restore.py`, `overview.py`, and `search.py` in this merged tree differ by SHA-256 from the P35S report because of the subsequent merge; I judged the assembled files directly.

---

## Required closing answers

- **Material findings:** `F-GP35S-01` through `F-GP35S-09` above (`01`, `02`, `08` are `must`). No `SERIOUS CHALLENGE` raised to accepted authority. No subagents were launched.
- **Realized results / gate evidence:** No test suite, database run, or gate evidence was produced or executed; only static code inspection and one stdlib hash/schema probe were performed. **Null envelope:** Examined the P35S diff, report, prior B42/B46 reviews, available D4/Amendment 8/9 texts, and the assembled F102 source paths listed above. Materially unexamined: live PostgreSQL concurrency and restart/crash behavior, Unix-socket log-copy execution, `upms upgrade` and restore end-to-end runs, mutant execution, large-mirror timing, and the absent Amendment 14–20 / W-66 to W-68 source texts. Materiality basis: the brief's criteria (owner data/privacy, true answer, ratified text, test's worth).
- **Variants:** None. One review pass over the supplied F102 export; no code edits or variant selection were performed.
- **Recorded tensions against accepted authority:** This review judged D4 implementation behavior against D4 0.85, Amendments 8 and 9 (D-219, D-220), and the brief's summary of A9 / Amendment 14; it did not rely on D1 or D2 authority for a consequential judgment, and no D1/D2 tension search was conducted. Unreachable in this export: Git history, hosted issues, private discussions, and the unexported Amendment 14–20 ratification and draft files (including W-66 to W-68). Two known D4 open items were observed in the read records: Amendment 8 §5.4's table text awaiting the "up to 45" row, and A9's silence on a silent/lagging standby or incomplete mirror (F-B46-06).
