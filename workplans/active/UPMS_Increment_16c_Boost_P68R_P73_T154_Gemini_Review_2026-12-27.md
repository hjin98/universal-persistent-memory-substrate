# Review of P68R, the P73 repair, and repaired tests (B70)

Governing protocol: SSDP 7.2.1. Reviewer: Gemini Helium (independent outside reviewer). Subject: merged export F159 (diffs 1–3 in `scratch/`). Authority: D4 0.85 and evidence 1.89 with Amendments 1–23 and 25–28.

## Verdict: **NO-PASS**

Three **must** findings remain: one in the P73 log repair (F-GB70-01), one in P68R's engine-cap enforcement for decision items (F-GB70-02), and one in `retry_replica`'s ordering when `startup_pending` and `repair_needed` are both set (F-GB70-03).

---

## Summary by brief question

1. **P68R.** B67's F-B67-09 (withdrawn/expired shared key reuse) is closed at all four reuse sites (`coordination.checks`, `offer_items`, `projection_rows`). F-B67-08 is mostly closed, except `_decision_item` in `search._coordination_details` still runs outside the engine cap (F-GB70-02). `CONFLICT_SHARE` reads only readable coordination records, so it reveals nothing hidden. `offer_items` lacking a total time limit, whole-key memory in `projection_rows`, and slower suppression lookups at very large batches break no sentence in force and leak no hidden records, and are noted as limits (F-GB70-04, -05, -07).
2. **P73 repair.** No lock-order cycle is introduced; the observed lock hierarchy is strictly ordered (`inst.backup_config_lock` → `ops.backup_config_lock` → `ops._lock` → `committer._commit_lock` → `log._lock` → `local._lock`, with `ops.resolution_lock` → `ops._lock`). However, `recovery_log.append` checks only the *last* local frame (`self._head`), so a body-byte flip in any *earlier* frame still lets new entries be written behind damage and breaks restart/repair (F-GB70-01, reproduced). And moving `_settle(None)` after `_finish_pending_disable()` leaves `retry_replica` unable to reach `startup_pending` repair when `repair_needed` is also true (F-GB70-03).
3. **Repaired tests.** Most changes are sound or stronger (`test_rt154_a_resumed_child_has_its_own_deadline`, the three lines in `test_BK10_...`, `test_increment16c7_db.py`, `test_index.py` S1, `test_logged.py` p70, `test_p65.py`, `test_lifecycle.py`, and the Gate B `kept_results` stand-ins). Two tests were mildly narrowed/loosened: `test_allocation_growth_db.py` (F-GB70-08) and `test_increment11e_repair3_db.py` (F-GB70-09). `test_rt154_the_daemon_goes_on_opening_and_rests_when_nothing_is_due` mocks the loop body without checking thread startup (F-GB70-10).
4. **Code that can go / duplicate mechanisms.** Unused `narrowed=None` branch in `discover._coordination` (F-GB70-11), duplicate local-file open/read in `recovery_log.append` and unused `request_id` parameter in `logged._settle` (F-GB70-12). Contrary to Claude's P73 review note, `daemon.py:163, 1332, 1347` (`inst.backup_config_lock`) **cannot** simply be removed: it guards `self._kit_public` between `op_backup_kit` and `op_backup_config_set`.

---

## Findings

### F-GB70-01 · **must** · High · `src/upms/recovery_log.py:778-781` (and test gap `tests/test_replica.py:1377`)
`RecoveryLog.append` checks only the last local frame (`self._head`) against `self._last_digest`. It does not verify earlier frames (`1 .. self._head - 1`). `FileLogCopy.append` (`src/upms/recovery_log.py:391-405`) checks only frame lengths (`read_frames`), not HMACs. If a body byte (not the length header) of an earlier frame is corrupted, `append` writes entry `self._head + 1` locally **behind the damaged frame** and leaves `repair_needed = False`.

- **Concrete case:** With 4 entries in local and off-site logs, flip one body byte in frame 3 (`log._offsets[2] + 10`).
  - *Replica with off-site unreachable (`flush=False`, or `flush_pending` raises `CopyUnavailable`):* `append(5)` succeeds behind corrupt frame 3 (`head = 5`, `repair_needed = False`). Subsequent `reconcile` (restart or `retry_replica`) finds frame 5 authenticated after the break at 3 and beyond `longest` (4), and raises `PositionConflict` — the service refuses to start or repair.
  - *Single-copy mode (`offsite is None`):* `append(5)` succeeds behind corrupt frame 3 (`head = 5`, `repair_needed = False`); `reconcile` raises `LogError(reason="invalid_chain")`.
  - *Replica with off-site reachable (`flush=True`):* `append(5)` succeeds and `flush_pending` sends frame 5 without reading frame 3, so `repair_needed` stays `False` while `log.entries()` raises `LogError(reason="invalid_chain")`.
- **Test gap:** `test_p73_a_request_before_the_repair_does_not_hold_it_up` (`tests/test_replica.py:1377`) flips the length header of frame 3 and the last byte of the last frame, never a body byte in an earlier frame.
- **How established:** **Reproduced** with a standalone Python probe against `upms.recovery_log` covering all three cases.
- **Smallest repair:** Verify the full authenticated local prefix (`authenticated_prefix` / `_prove_local`) on the bytes `local.append` already reads (or before writing in `append`), raising `self._damage()` without writing or advancing `_head`, and add an earlier-frame body-byte flip case to `test_p73_a_request_before_the_repair_does_not_hold_it_up`.

### F-GB70-02 · **must** · Medium · `src/upms/search.py:2770-2782`
In `_coordination_details`, `same_key_relations` runs inside `_metadata_window(conn, deadline)` with `_CountConnection(conn, deadline, spent)` and `check=check`. Immediately after that `try ... except MetadataBudget:` block, `_decision_item(conn, committer.tenant_id, caller, hit.revision, scopes)` runs on the **raw `conn`**, outside `_metadata_window`, with no `_CountConnection` and no `check` — even immediately after `same_key_relations` raised `MetadataBudget`.

- **Concrete case:** A search or `get_context` hits a coordination record with `coord_kind == "decision"` and many `basis_records` (or a slow query in `withdrawn_basis` / `authz.readable` / `authz.deleted_link`). When the engine cap expires in `same_key_relations`, `row["conflicts"]` is set to `None`, and line 2781 still executes `_decision_item` with no `statement_timeout` or budget check (including `withdrawn_basis`'s two scans across `canonical.control` and `canonical.coordination_action` and per-basis `authz.readable`/`deleted_link` calls).
- **How established:** **Reasoned** from source inspection (`src/upms/search.py:2770-2807`, `src/upms/coordination.py:1304-1361`).
- **Smallest repair:** Run `_decision_item` inside `_metadata_window(conn, deadline)` using `_CountConnection(conn, deadline, spent)` (with `check`), and handle `MetadataBudget` explicitly instead of running past the cap.

### F-GB70-03 · **must** · Medium · `src/upms/logged.py:749-766`
In `retry_replica`, line 755 skips local repair when `self.replica.startup_pending` is true, line 758 runs `self._finish_pending_disable()`, line 763 runs `self.log.reconcile_offsite(self.replica.log_copy)` (the only path that clears `startup_pending` during reconnect), and line 766 runs `self._settle(None)`.

- **Concrete case:** If `self.replica.startup_pending` is true and `self.log.repair_needed` is true (for example, local damage discovered by `entries()` / `prove_offsite()` during `status` while startup reconciliation is still waiting for the second copy), line 755 is skipped and line 758's `_finish_pending_disable()` calls `self.log.entries()`, which raises `LogError` before line 763 can repair from `log_copy`. Every subsequent retry hits the same error and never reaches line 763. Likewise, if `_uncertain` is set with local damage while `startup_pending` is true, `_finish_pending_disable()` runs before `_settle(None)`, sets `_damaged = True`, and traps subsequent retries in the same loop.
- **How established:** **Reasoned** from `src/upms/logged.py:749-766`, `src/upms/logged.py:806-815`, and grep of all assignments to `startup_pending`.
- **Smallest repair:** Do not call `self.log.entries()` in `_finish_pending_disable()` before `startup_pending` repair runs when `self.log.repair_needed` is true (or catch `LogError` there when `startup_pending` is true so line 763 can reconcile from `log_copy` first), and keep `_settle(None)` ordered consistently with `_finish_pending_disable()`.

### F-GB70-04 · **limit** · Medium · `src/upms/coordination.py:557-575, 1070-1225`
`offer_items` (`coordination.py:561`) materializes `rows = list(_open_rows(...))` and calls `same_key_relations(..., check=lambda: None)` with no total time limit. `projection_rows` (`coordination.py:1076-1092`) loads all matching rows, keys, `prefetch` references, and opened `ProjectedRecord` values into memory at once. On a very large shared key, `search` bounds wall time via `_metadata_window`/`check()` but not the memory of rows fetched before the cutoff; `offer_items` bounds neither time nor memory.

- **Assessment:** Does not break a sentence in force (D4 §16 bounds engine time for search/discover; §§10.10 and 12.1 bound key offers by content and pages). Matches items 1–2 of P68R's "What stays open".
- **How established:** **Reasoned** from source inspection.
- **Smallest repair:** If large shared keys become realistic, stream/page `projection_rows` and decide an offer time cap in D4 before enforcing one in code.

### F-GB70-05 · **limit** · Low · `src/upms/search.py:71, 1325-1327`
`CONFLICT_SHARE = 0.1` is an agent-chosen default rather than a contract value. Because `if records:` checks only the list returned by `_coordination_population`, hidden coordination records do not affect it (good). However, any scope with even one readable coordination record forfeits 10% of `execute`'s `engine_cap` even when zero coordination records match the query.

- **How established:** **Reasoned** from source inspection.
- **Smallest repair:** Confirm the 10% default with the owner, or reserve conflict time only when coordination records can match the query.

### F-GB70-06 · **limit** · Low · `src/upms/search.py:2972, 3418` and `src/upms/coordination.py:1242-1257`
When conflicts are cut off, JSON honestly reports `item["conflicts"] = None` and coverage reports `route: "conflicts", part: "coordination records", reason: "work_budget"` with `status: "budget_limited"`. In the text rendering, however, `coordination.conflicts_text(item)` treats `None` the same as `[]` (`row.get("conflicts") or ()`) and emits nothing on the item's own line. When a page mixes evaluated zero-conflict hits with cut-off hits, the text does not identify which record's conflicts are unknown.

- **How established:** **Reasoned** from source inspection.
- **Smallest repair:** Emit a short marker (for example, `Conflicts: unknown (work_budget).`) on the item line when `item.get("conflicts") is None`.

### F-GB70-07 · **limit** · Low · `src/upms/authz.py:441-446`
The `suppression` CTE filters by `c.target_refs ?| (SELECT array_agg(revision_id) FROM targets)`. Empty `targets` yields `NULL` (falsy, zero rows), and the outer join still checks `sup.tenant_id = t.tenant_id`, so there is no cross-tenant leak. It still omits a `c.tenant_id` filter inside the CTE, expands all elements of matched multi-target controls, and (per P68R's measurements) is slower than F154 for 5,000-row batches in stores with many suppressions.

- **How established:** **Reasoned** from source inspection and P68R's reported timings.
- **Smallest repair:** Leave as a known scaling limit unless multi-tenant stores or 5,000-row batches dominate, in which case filter by tenant and consider batching `targets` in `authz.py`.

### F-GB70-08 · **limit** · Medium · `tests/test_allocation_growth_db.py:410-411`
In `test_W18_the_processes_together_stop_at_the_reserve_and_barriers_and_purge_continue`, `capture_files` already paused after 3 files until `beside()` (with `# the notes go on`). Now `capture_notes` also pauses after 5 notes until `beside()` returns true (both indexing and embedding completed at least one job). Both writers resume afterwards, and the reserve stop, `disk_reserve` refusals, barriers, and purge still run. However, both writers now pause in a quiet lull while indexing and embedding finish, so the test no longer proves embedding runs concurrently *beside live note ingestion* (as line 491 states).

- **How established:** **Reasoned** from `tests/test_allocation_growth_db.py:385-492`.
- **Smallest repair:** State the pause honestly in the test note/assertion, or fix worker scheduling fairness if W-18 requires embedding to make progress during uninterrupted note capture.

### F-GB70-09 · **limit** · Low · `tests/test_increment11e_repair3_db.py:195-221`
`structure_size` now averages over 16 seeded randomizations of `as_of` fractional digits and `scope` IDs in addition to opaque tokens, checking only `mean <= 500` with no margin. As F-RT154-05 noted (reported mean 498.9, ±4 tokens per identity and ±20 per opaque token), individual real pages with unlucky random tokens or IDs can exceed 500 tokens while the mean passes.

- **How established:** **Reasoned** from `tests/test_increment11e_repair3_db.py:195-221` and T154 Claude review.
- **Smallest repair:** Also assert or report the worst-case draw (or leave a stated margin below 500).

### F-GB70-10 · **wish** · Low · `tests/test_opening.py:687-695`
`test_rt154_the_daemon_goes_on_opening_and_rests_when_nothing_is_due` invokes `daemon.Daemon._open_replacements(service)` directly on a `SimpleNamespace` with mocked `opening.poll`. It proves the loop body polls until `more=False` and sleeps `0.5` s, closing F-RT154-01's loop check, but does not verify that `Daemon` actually starts that thread (`src/upms/daemon.py:2865`) or opens a real waiting replacement end-to-end.

- **How established:** **Reasoned** from `tests/test_opening.py:687-695` and grep of `_open_replacements`.
- **Smallest repair:** Add a brief check that `Daemon` starts `_open_replacements`, or note the mock boundary.

### F-GB70-11 · **wish** · Low · `src/upms/discover.py:113, 147-148`
Every production caller of `discover._coordination` passes `narrowed` (a dict, using `narrowed={}` as a sentinel in `discover.count:374`) and `visit`. The `narrowed is None` branch (`else 256` at line 113 and `found.append(...)` at lines 147–148) is used only by two test calls (`tests/test_lookup_plans_db.py:161, 203`).

- **How established:** **Reasoned** from grep across `src/` and `tests/`.
- **Smallest repair:** Update those two test calls to pass `visit` (or remove the sentinel) and drop the dead `narrowed is None` path.

### F-GB70-12 · **wish** · Low · `src/upms/recovery_log.py:778-781` and `src/upms/logged.py:190`
`RecoveryLog.append` separately opens, seeks, and reads frame `self._head` immediately before `FileLogCopy.append` reads the whole file again (`src/upms/recovery_log.py:391`). Folding verification into the bytes already read removes the duplicate I/O and fixes F-GB70-01. Separately, `LoggedOperations._settle(self, request_id: str | None)` (`src/upms/logged.py:190`) ignores `request_id`.

- **How established:** **Reasoned** from source inspection.
- **Smallest repair:** Verify the local prefix once on the already-read bytes, and drop the unused parameter on `_settle` when convenient.

---

## Minor checks with no defect found

- **Shared-key reuse (`coordination.py:198-218, 572, 1129-1142`):** `_use_again` calls both `crypto.check_read(revision)` and `crypto.check()` before reusing cached keys in `checks`, `offer_items`, and `projection_rows`. (In `projection_rows:1132`, a previously failed `_open` stores `None`, so later records sharing that key skip `_use_again`; no withdrawn key value is returned, though a later `KeyWithdrawn` waits for the next check.) `checks()` and `projection_rows()` each keep their own key cache (minor duplication; `projection_rows` also handles `key_deleted` inline).
- **Single normalization (`analyzer.py:191-200, 298-301`):** `normal` is a truthy 3-tuple; when `place is None`, `size == len(text)`, so `starts` and `ends` are never mutated.
- **Late discovery batches (`discover.py:121-129, 185-193`):** `if stop(): return` follows `authz.readable_revisions`, preventing late batches from contributing to counts. The 5 ms throttle on `statement_timeout` refresh can overrun a deadline by up to ~5 ms, as stated in P68R.
- **Other repaired tests:**
  - `test_rt154_a_resumed_child_has_its_own_deadline` (`tests/test_increment16c5_round1.py:787-831`): real database and paused log append; sound.
  - Three lines in `test_BK10_reissued_redaction_uses_child_deadline_during_held_append` (`tests/test_increment16c5_round1.py:473-483`): keep the original entry readable so `_reissued_fence` is tested (matches F-RT154-02).
  - `test_increment16c7_db.py:106-111` (`crash_cutover`): **stronger**; asserts `{"error": "payload_unavailable", "reason": "database"}` per ratified Amendment 26 part C (D-237).
  - `test_index.py:361` (S1 blocked cleanup): mock updated from `worker.psycopg.connect` to `worker.connect`, matching `src/upms/worker.py:31`.
  - `test_logged.py:872-889` (`test_p70_proved_damage_of_admitted_configuration_is_accounted`): calls `conn._error_reply` directly after `_account_owner_refusals` was replaced under Amendment 28 (D-240); still verifies bare accounting and `release_unavailable` fallback (it does not exercise `restore_review`).
  - Gate B stand-ins (`test_gateb_integration.py:1563`, `test_gateb_routing.py:1143`): add `kept_results = {}`, matching `ArchiveOperations.__init__` (`src/upms/backup.py:1476`).
  - `test_p65.py:790-796` and `test_lifecycle.py:500-501`: match current ratified rules (the current `test_p65.py` is tighter than diff 2, asserting the specific SQL cut).
- **`daemon.py:163, 1332, 1347` (`inst.backup_config_lock`):** verified it protects `self._kit_public` between `op_backup_kit` and `op_backup_config_set`; not removable as dead.

---

## Scope: files read, commands run, and not examined

- **Reports and diffs read:** `scratch/1-P68R.diff`, `scratch/2-lead-after-F155.diff`, `scratch/3-lead-tests-since-F156.diff`; P55C/P68 Sol review (B67), P68R report, P73 report and Claude review, T154 report and Claude review.
- **Authority files read:** owner ratification records for Amendments 14/15/16/17/19/20 (D-226–231), 21/22/23/25 (D-232–235), 18 (D-238), 26 (D-237), and 28 (D-240, D-241); targeted sections of D4 0.85 (§12.1, §13.1, §16, readings), evidence 1.89 (W-18), W22 revision 2, W26, and `history/SEMANTIC_EVOLUTION.md`.
- **Source and test files inspected:** `src/upms/analyzer.py`, `authz.py`, `coordination.py`, `crypto.py`, `daemon.py`, `discover.py`, `logged.py`, `overview.py`, `recovery_log.py`, `search.py` (and grep checks in `backup.py`, `worker.py`, `replica.py`, migrations); `tests/test_allocation_growth_db.py`, `test_gateb_integration.py`, `test_gateb_routing.py`, `test_increment11e_repair3_db.py`, `test_increment16c5_round1.py`, `test_increment16c7_db.py`, `test_index.py`, `test_lifecycle.py`, `test_logged.py`, `test_opening.py`, `test_p65.py`, `test_replica.py` (via diff).
- **Commands run:** directory listings, `wc -l`, `grep` searches across `src/`, `tests/`, `workplans/active/`, and `history/SEMANTIC_EVOLUTION.md`; and one short standalone Python probe in a temporary directory importing `upms.recovery_log` to test appending behind an earlier-frame body-byte flip (Tests A, B, C; no PostgreSQL, no daemon, no test suite).
- **Not examined:** full test suites or DB-backed probes (machine busy, no test modules run), Unix-socket tests, real KMS/archive providers, real power loss or suspend, `ops-draft/upms-luks.sh`, external/unexported benchmark logs or scratch probe directories referenced in reports, and unrelated areas of `src/upms/`.

---

## Closing statements

- **Material findings.** F-GB70-01 to F-GB70-12 above (three musts: F-GB70-01, -02, -03; six limits: F-GB70-04 to -09; three wishes: F-GB70-10 to -12). No other agents were launched. No SERIOUS CHALLENGE to ratified text was raised.
- **Realized results and null envelope.** This review ran one synthetic pure-Python probe against `upms.recovery_log` (reproducing F-GB70-01) and inspected author-reported runs; it did not prepare gate evidence or run test modules. Null envelope: examined code/diffs/authority listed above and one in-process file-log probe; excluded DB-backed execution, Unix-socket paths, real providers/disks/suspend, owner data, host checks, full-size performance measurements, and scientific results.
- **Variants.** The probe exercised three configurations of one product state (F159): replica with `flush=False`, single-copy (`offsite=None`), and replica with `flush=True`, each with one body byte flipped in frame 3. No product edits or held-out data were used. Lineage: F153/F154 → F155 → F156 → F159.
- **Accepted authority tensions.** Searched W22 revision 2, W26, `history/SEMANTIC_EVOLUTION.md`, D4 0.85, evidence 1.89, and the owner ratification records for Amendments 14–28 for recorded tensions (`SC-16C8C-01`, `F-080-01`, `F-A4-14`, `F-A4-21`, `F-D122-01`, `F-W26-01`, `SC-D205-R3-01`, `F-D207-R3-01`, `CONFLICT_SHARE`, `engine cap`). Found: `SC-16C8C-01`/`F-080-01` settled by D-209; `F-A4-14`/`F-A4-21` settled by D-214; `SC-D205-R3-01` answered by D-208; open items `F-D122-01`, `F-W26-01`, `F-D207-R3-01`, and `F-FS7-04` unchanged; no new tension against accepted D1/D2/D3/D4 text was found. Could not reach: Git history (export has no `.git`), other branches, hosted issues, private deliberations, or unexported benchmark/probe directories.
