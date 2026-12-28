> Filed by the lead without changes to the review. Codex's own pass (B77) was stopped by its provider's filter, so Gemini made this one by reading only. The lead's check of each point: F-GB77-02 is not right (`daemon.py` calls the backfill inside `committer.reading()`), nor is -08 (`attempts` is set to 0 when a rebuild or a rotation starts). -01 needs a daemon that hangs past its lease and a second takeover: a limit; the case inside one process is repaired. -04 concerns only stores of older code: a limit. -03, -10, -11 and -13 are repaired. -05, -06, -07, -09 and -12 are limits.

# Code review B77: writes, state and deletion

**Overall verdict: NO-PASS.** Five `must` findings remain open across the lead's repairs (steps 01–03), P81, P84/Amendment 2 vote 8c, and T161.

No finding below was dynamically reproduced: the sandbox's system `python3` has no `psycopg`, and no environment outside this folder was read. Every finding is **reasoned** from the source, diffs, reports and test files listed at the end.

| # | Question | Verdict | Key findings |
| --- | --- | --- | --- |
| 1 | Steps 01 to 03: lead's repairs (B76, P79, T164) | **does not hold** | F-GB77-01 (must), F-GB77-02 (must), F-GB77-04 (must), F-GB77-05 (limit) |
| 2 | P80: removed code and small product points | **holds** | Removals reviewed match their stated guards; `_error_reply` handles unknown/non-string ops as `"unknown"` |
| 3 | P84: label backoff on key-store outage, and `status` | **holds with limits** | F-GB77-07 (limit), F-GB77-08 (must, on P84's rotation hole check vs Amendment 2 vote 8c) |
| 4 | P81: coordination correction, closed records and other points | **does not hold** | F-GB77-03 (must), F-GB77-09 (limit) |
| 5 | P90 and `_admit_offer`: deletion clears label from stored key offers | **holds with limits** | F-GB77-06 (limit) |
| 6 | T161, T164, T165 and lead test changes (sample of 20+ tests) | **does not hold** | F-GB77-10 (must), F-GB77-11 (limit), F-GB77-12 (limit) |
| 7 | Code that can go without breaking a sentence in force | **holds with limits** | F-GB77-13 (wish) |

No `SERIOUS CHALLENGE` to ratified text is raised.

---

## Findings

### F-GB77-01 · High · must — A second takeover erases a live predecessor daemon from the barrier wait
- **Exact sentence and place:** D4 0.86 §13.2 (as cited in `workplans/active/UPMS_Increment_16c_Boost_T164_Report_2026-12-27.md`, F-T164-02: a holder clears only by its own discard or its confirmed exit, "after a restart too"; "A closed connection or a signal sent is not enough"). Code: `src/upms/committer.py:350-351`, `src/upms/committer.py:454-455`, `src/upms/release.py:739-744`, `src/upms/release.py:754-765`, `src/upms/process.py:55-73`.
- **Concrete case:**
  1. Daemon `A` opens a note and holds it, then its lease expires while `A` keeps running.
  2. Daemon `B` takes the lease (`B.predecessor = A`).
  3. Daemon `B` restarts (or is replaced) and exits cleanly; daemon `C` takes the lease (`C.predecessor = B`), overwriting `upms_meta.committer.holder`.
  4. `C` commits a removal and calls `_wait_for_predecessor`. `process.exited(B)` returns `True`, `C.predecessor` is cleared to `None`, and the removal is confirmed while `A` is still alive holding the text.
  5. Two related defects sit in the same lines: `last = ":".join(before[0].split(":")[1:-1])` (`src/upms/committer.py:454`) drops the hostname, so `process.exited` checks the local PID table even if `before` ran on another host; and `deadline = max((b.began for b in barriers if b is not None), default=-math.inf) + seconds` (`src/upms/release.py:756`) becomes `-math.inf` when all barrier entries are `None` (for example, on retry after a restart), causing an immediate `barrier_deadline_failed` without waiting `seconds`.
  6. Also, `src/upms/release.py:739` skips `_wait_for_predecessor` when `before_position is not None` (proactive suppression).
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `Holders.test_restarting_the_successor_does_not_erase_a_live_holder` targets case 1–4.)
- **Smallest repair:** Persist a set of unconfirmed previous holder identities (including hostname) in `upms_meta` rather than a single in-memory `predecessor` string; keep every entry across `acquire()` until `process.exited` confirms exit on the matching host (never clear an entry whose host differs); and use `time.monotonic() + seconds` when no local `Barrier` object exists.

### F-GB77-02 · High · must — `referents.backfill` is not a registered reader and does not re-check tombstones when updating
- **Exact sentence and place:** D4 0.86 §13.2 / `src/upms/README.md` (P72: "Each holder of an opened text or key in `upmsd`, background steps included, is registered (`Committer.reading`) before the snapshot that authorizes it, or works under the commit lock or the operations' lock") and core §9.4 (after a removal commits, each new use is refused). Code: `src/upms/referents.py:13-51`.
- **Concrete case:**
  1. `backfill` takes a snapshot (`src/upms/referents.py:14`) and selects a note that is not yet tombstoned (line 24–25; it also checks only `d.revision_id`, not `r.logical_id`).
  2. Before `coordination._open` (`src/upms/referents.py:34`) unwraps the note's key, a deletion commits and confirms. Because `backfill` never enters `committer.reading(...)`, the deletion does not wait for it. `backfill` opens the deleted note's sealed declaration and holds its plaintext after confirmation.
  3. `index_batch` (`src/upms/referents.py:42-49`) runs `UPDATE canonical.declaration SET mention_key = %s` with no `NOT EXISTS (SELECT 1 FROM canonical.tombstone ...)` guard, so it writes a new keyed digest for a deleted note after the removal commits.
- **Evidence:** Reasoned only.
- **Smallest repair:** Register `committer.reading(...)` around the snapshot and `_open` loop, and add `AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = d.tenant_id AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))` to both the `SELECT` (`src/upms/referents.py:24-25`) and the `UPDATE` (`src/upms/referents.py:42-49`).

### F-GB77-03 · High · must — `lifecycle.prepare` runs `_replacement` before `_may_replace`
- **Exact sentence and place:** D4 0.86 Amendment 2 vote 8b (§12.3: superseding a coordination record "needs an open record and the right of §12.1 item 4; on a closed one it is refused with `revision_conflict`, since no status returns to `open` (core §6.9)... An attempt without the right is recorded as a conflict and changes nothing"). Code: `src/upms/lifecycle.py:261-267`, `src/upms/lifecycle.py:328-338`.
- **Concrete case:**
  1. **Closed record with unreadable body:** a coordination record is closed and its `sealed` bytes are damaged. `correct` with a `replacement` calls `_replacement()` (`src/upms/lifecycle.py:262`), which calls `_coordination_document()` -> `coordination._open()` (`src/upms/lifecycle.py:338`), raising `payload_unavailable` instead of `revision_conflict` with `current_revision`.
  2. **Non-curator session on another author's record:** `prepare()` runs `_replacement()` (opening the target body, checking `capture._never_store` on the replacement, and checking `capture._quota`) before `_may_replace()` (`src/upms/lifecycle.py:265`). If the target body is unreadable, the replacement hits a never-store pattern, or the scope is at quota, the caller gets `payload_unavailable` or `capture_rejected` instead of `status: conflict`.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `Writes.test_closed_revision_with_an_unreadable_body` targets case 1.)
- **Smallest repair:** Determine `mode` (`"replacement"` vs `"retraction"`) first and, for `kind == "coordination"`, run `_may_replace(...)` before calling `_replacement(...)` and `capture._quota(...)`.

### F-GB77-04 · Medium · must — Pre-P79 rebuild queue rows no longer reserve their `request_id` across tiers or rotations
- **Exact sentence and place:** D4 0.86 §6.2 ("One request has one operation and one scope"; Amendment 13). Code: `src/upms/index_jobs.py:818-832`, `src/upms/index_jobs.py:841-862`, `src/upms/index_jobs.py:920-952`.
- **Concrete case:** Step 02 replaced `_unused` (which checked `canonical.index_rotation` and all `serving.{tier}_rebuild` tables) with `_bind_request` (which checks only `canonical.idempotency` and `pending_request`). On a store holding an older rebuild row in `serving.e1_rebuild` with no row in `canonical.idempotency`:
  1. `queue(scope, request, "E2")` or `rotate(scope, request)` passes `_bind_request` and accepts a second operation under the same `request_id`.
  2. Retrying `queue(scope, request, "E1")` hits the early `return` at `src/upms/index_jobs.py:926-928` without backfilling `canonical.idempotency`, leaving the identity unreserved.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `Index.test_old_queue_row_reserves_the_request_for_every_tier` targets case 1. Note: P79 review F-RP79-04 mentioned this as a limit, but because it regresses pre-P79 `_unused` and breaks §6.2 on upgrade, it is a `must`.)
- **Smallest repair:** In `_bind_request`, when `prior is None`, also raise `idempotency_conflict` if `request_id` already exists in `canonical.index_rotation` or any `serving.{tier}_rebuild` table; when `queue` finds an existing row for the same tier with `binding is not None`, store its receipt.

### F-GB77-05 · Low · limit — `index_jobs.barred_units` omits `deleted_link` for purged links carrying a tag not allowed in tier A
- **Exact sentence and place:** D4 0.86 §12.6 (authored descendants are not deleted) and `src/upms/authz.py:253-261`, `412-430` vs `src/upms/index_jobs.py:137-159`.
- **Concrete case:** A rendering `dependent` links via `edit_link_refs` to rendering `link`, which carries a tag allowed by `authz.TAG_SEMANTICS` (so `authz.deleted_link` returns `True`) but absent from `embedding.SATISFIED_TAGS`. After `link` is deleted and purged, `canonical.rendering` has no row for `link`, but `canonical.record` retains its `restriction_tags`. `authz.readable` returns `True` for `dependent`, whereas `barred_units(conn, tenant, "A", [dependent])` calls `dependencies_allow` with `deleted_link=None`, reads `link`'s tags, and returns `{dependent}` (with manifest reason `tags_unsatisfiable`).
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `Index.test_tagged_link_with_a_readable_deleted_marker` targets this.) Rated **limit** rather than `must` because it does not leak data (it errs toward excluding from tier A) and matches pre-P79 behavior (`LEFT JOIN canonical.record o` already read purged links' tags).
- **Smallest repair:** Decide whether a purged link's tag may still bar tier A on surviving authored descendants; if not, pass a tombstone check for `deleted_link` in `barred_units` (or stop joining `restriction_tags` on tombstoned `edit_link_refs`).

### F-GB77-06 · Medium · limit — Unlogged writes reusing an existing key (or exact system-key offers) leave an archived offer intact after restore and deletion replay
- **Exact sentence and place:** D4 0.86 §6.2 (deleted content leaves the result record) and Amendment 4 vote 2a ("Names once proposed for coordination records, and old task names, may stay too"). Code: `src/upms/committer.py:725-727`, `src/upms/coordination.py:669-691`, `src/upms/coordination.py:729-733`, `src/upms/coordination.py:822-825`.
- **Concrete case:**
  1. `_admit_offer` (`src/upms/coordination.py:729-733`) correctly clears `reserved` when `r.commit_position <= s.cut`, so a post-restore write cannot collide with IDs a lost write may have used.
  2. When an offer is archived *before* a write uses `{"reuse": K1}` (for a closed key `K1` not in `similar_keys`), the archive's `related_revisions` contains only `reserved` (and any `similar_open_records`, `similar_keys`, or explicit `key_id`). Because `record_coordination` is unlogged, restoring that archive and replaying `drop([K1])` leaves the offer's `sealed` body intact.
  3. Similarly, an offer made with `{"system": s, "identifier": id}` for an existing system key does not add `key_id` in `src/upms/committer.py:726-727`; it is linked only at write time (`src/upms/coordination.py:823`). An unused offer also retains its proposed label indefinitely.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `Offers.test_archive_before_use_of_existing_closed_key` targets case 2; P90's report already disclosed unused offers, second writes, and reused keys.)
- **Smallest repair:** Resolve existing `{"system", "identifier"}` keys into `related_revisions` at offer creation time (`_offer` / `_store_result`). The closed-key reuse gap after an unlogged write is inherent unless writes are logged or Amendment 4's disclosed retention covers it.

### F-GB77-07 · Medium · limit — Label backoff is invisible in `upms status`, adds up to 1 h wait after recovery, and does not cover `disk_reserve`
- **Exact sentence and place:** P84 brief / `src/upms/label_index.py:84`, `src/upms/label_index.py:166-181`, `src/upms/daemon.py:1070-1145`, `src/upms/db/migrations/0022_label_outcomes.sql:13-14`.
- **Concrete case:**
  1. **Unseen by `status`:** A grep of `src/upms/` shows nothing outside `label_index.py` and `purge.py` reads `serving.a_label`. `op_status` (`src/upms/daemon.py:1070-1145`) reports `queue_depth`, `coverage.unindexed_spans`, `coverage.deferred_language`, and `opening`, none of which change while a label is backed off on `kms` or `key_deadline`. Only a key offer reports `label_embedding` / `stored_vector_unavailable`.
  2. **Post-recovery delay:** Backoff is `30 * 2^min(attempts, 7)` capped at 3,600 s (`RETRY_BASE_SECONDS = 30`, `RETRY_MAX_SECONDS = 3600`, `RETRY_MAX_EXPONENT = 7`) and is never reset when KMS returns, so a label can wait up to ~1 h after recovery. It does not wait forever once KMS is up.
  3. **Not retried with backoff:** If `disk_reserve` triggers between `begin` and `publish` (or `refuse` raises `revision_conflict`), `run_once` lets the error propagate and retries every 0.5 s (creating an `uncertain` processing row each time for `disk_reserve`). While KMS stays down permanently, each pending label still commits 1 manifest + 2 processing rows + 2 positions per hour.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_product.py` `LabelStatus.test_label_backoff_changes_owner_queue_status` targets case 1.)
- **Smallest repair:** Include owner-only counts of `serving.a_label` rows in backoff (grouped by `reason`, with earliest `retry_after`) in `op_status`, and check KMS availability before `begin()` so an outage writes no manifest/processing rows and does not trigger 1 h backoff on healthy labels.

### F-GB77-08 · Medium · must — `index_jobs.publish` counts pre-rebuild failures toward the two-failure hole threshold
- **Exact sentence and place:** D4 0.86 Amendment 2 vote 8c (§9.5: "A span whose text failed to open twice in this rebuild does not hold back the switch if another text of the same scope can be read at the check that decides it; this also holds when the index key is rotated (§9.6)"). Code: `src/upms/index_jobs.py:1463-1471`.
- **Concrete case:** P84 enabled rotation switches with a proven hole (`src/upms/index_jobs.py:1462`), using the existing `serving.index_retry` query (`attempts >= 1 AND isolated AND reason = ANY(...)`), which is keyed by `(tenant, scope, tier, program)` and not by the current rebuild. A span that failed once before this rebuild started and once during it satisfies the threshold and is skipped as a hole in violation of Amendment 2 vote 8c.
- **Evidence:** Reasoned only. (Amendment 2 draft 5 itself flagged this gap before ratification.)
- **Smallest repair:** Scope the `attempts` counter used by `publish` to the current rebuild (for example, bind `serving.index_retry` rows to the active rebuild request ID or `rebuild_cut`).

### F-GB77-09 · Low · limit — Nonexistent remote folder reports `no_valid_archive`
- **Exact sentence and place:** `src/upms/restore_command.py:365-393`, `src/upms/backup.py:2421-2445`.
- **Concrete case:** `restore.py:107-108` already carries Amendment 2 vote 2a/b's warning (`"No other backup was searched for cleaned notes or removals."`), and `backup.discover` cleans up beaten candidates (`os.path.dirname(beaten.validated.root)` is `opened`, since `archive.py:1305` sets `root` to `workdir/parts`). As P81 noted, a nonexistent remote folder cannot be distinguished from an empty one by rclone listing, so both report `no_valid_archive` (exit 1).
- **Evidence:** Reasoned only.
- **Smallest repair:** Acceptable as a disclosed limit of rclone listing, or probe folder existence explicitly if supported.

### F-GB77-10 · Medium · must — `test_X21_a_large_hub_takes_its_quarter_and_no_more_in_the_packer` passes with retrieval capped at 1 item
- **Exact sentence and place:** `tests/test_increment16c8c_db.py:1050-1072` (comment at line 1070: "No checkpoint and more hits than fit: the hub has its 25 %, to within one line, and retrieval the rest").
- **Concrete case:** The test asserts `answer["retrieval"]["omitted"] > 0`, `sum(hub) <= room // 4`, and `sum(hub) > room // 4 - 2 * max(hub)`. It never checks that retrieval fills the remaining ~75%. Changing `while hit_end < len(hits):` in `overview.pack` to `while hit_end < min(len(hits), 1):` leaves the test passing.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_mutants.py` `Context.test_survives_a_one_item_cap_on_retrieval` targets this.)
- **Smallest repair:** Also assert that `hits` fills `room - sum(hub)` up to one item's size (and `len(answer["retrieval"]["items"]) > 1`).

### F-GB77-11 · Low · limit — `test_T16a_U5` tests only single-step omissions, not other rejected registry shapes
- **Exact sentence and place:** Evidence 1.90 T16(a) U5 ("every kind of registry that the table rejects for that action, among them each admitted one with a single step left out where the rest is not admitted"). Code: `tests/test_t165.py:588-606`.
- **Concrete case:** Matches its own docstring (`every_admitted_registry_without_one_of_its_steps_is_refused`), but for `start` it only removes one step from the complete registry (`whole`). A partial registry such as `{1}` is never checked, so mutating `migrate.admission({1}, "start")` to `"ADMIT"` leaves the test passing.
- **Evidence:** Reasoned only. (`scratch/probes/test_b77_mutants.py` `Registry.test_survives_admitting_an_incomplete_start_registry` targets this.)
- **Smallest repair:** Add cases covering other rejected shapes (prefix-only like `{1}` and `{1, 2}`, unknown step, failed/in-progress status, wrong digest).

### F-GB77-12 · Low · limit — Other weak assertions or missed cases in the sampled tests
- `tests/test_readers.py:888-903` (`test_W90_R4_the_backfill_of_mentions_opens_no_deleted_note`, T164): deletes the note *before* `backfill()`'s snapshot, so it never tests a deletion racing between snapshot and `_open` or before `index_batch` (passes without `committer.reading()` or the `UPDATE` tombstone check).
- `tests/test_committer.py:337-352` (`test_W90_R4_a_removal_after_a_takeover_waits_for_the_daemon_that_still_lives`, T164): calling `self.committer.barriers.clear()` before `confirmable` triggers `deadline = -math.inf` in `release._wait_for_predecessor` (F-GB77-01), so the second assertion returns `False` immediately instead of waiting `0.1 s`. It also never tests a two-hop takeover (`A -> B -> C`, `B` exits while `A` lives).
- `tests/test_index_rebuild_db.py:1481-1495` (`test_rp79_a_purged_link_bars_no_rendering`, step 02): tests only an untagged purged link, not a tagged one (F-GB77-05).
- `tests/test_t165.py:178-212` (`test_T84_an_unconfirmed_preview_deletes_nothing_however_long_the_maintenance_runs`, T165): calls `purge.tick`, `index_outbox.drain_ready`, `projection.run`, `capture.expire_uncommitted`, and `lifecycle.expire_stages` directly; never runs the scheduled-deletion controller loop or daemon timer.
- `tests/test_t165.py:410-436` (`test_CM_2_every_kind_of_refetch_checks_the_current_eligibility`, T165) and `tests/test_t165.py:555-582` (`test_T13_a_and_b_a_closed_restore_derives_nothing`, T165): single mutations are masked by a second check (release gate / missing committer), and `Closed` compares row counts rather than contents (both noted in T165's report).

### F-GB77-13 · Low · wish — Dead branch in `index_jobs.rotate`
- **Exact sentence and place:** `src/upms/index_jobs.py:848-849` (`if binding is None: raise UpmsError("processing_deferred", reason="index_not_due")`).
- **Concrete case:** Both `canonical.idempotency` and `canonical.index_rotation` are stored in `canonical`. Whenever `binding is None` (an `idempotency` row already exists for `index_key_rotate`), `existing` at lines 841–847 is already non-None and returns first. (P79 review F-RP79-09 also flagged this.)
- **Verified NOT dead (contra T161):** `lifecycle.finish`'s sender wait (`src/upms/lifecycle.py:691`) is used by reissue paths without `watch_fence`; `purge.py:145-150`'s `building` branch remains needed for deletions committed by pre-withdrawal code.
- **Smallest repair:** Remove `src/upms/index_jobs.py:848-849`.

---

## Sample of tests reviewed (Question 6 — 22 tests)

- **T165 (all 15 in `tests/test_t165.py`):** `test_T02a_every_content_read_held_after_its_commit_writes_nothing_of_the_changed_record`, `test_T63_every_write_of_one_session_names_exactly_the_releases_before_it`, `test_T63_under_the_conservative_binding_every_agent_session_shares_one_group`, `test_T84_an_unconfirmed_preview_deletes_nothing_however_long_the_maintenance_runs` (gap: controller loop not run), `test_T150_a_wrong_but_readable_referent_is_accepted_and_shown_as_the_writers_own`, `test_T160_each_statement_names_its_own_record_and_the_classes_keep_their_limitations`, `test_T159_the_final_answer_sizes_what_each_of_two_narrowings_left_out`, `test_T144_a_new_span_and_a_rendering_of_an_old_one_are_found_while_a_merge_is_held`, `test_CM_2_every_refetch_is_charged_until_the_budget_ends_and_no_reference_ever_stands_in`, `test_CM_2_every_kind_of_refetch_checks_the_current_eligibility` (masked mutation), `test_T173_the_report_of_two_mixed_tasks_equals_what_the_tap_captured`, `test_T168_a_crash_after_the_missed_target_serves_nothing_and_stays_reported`, `test_T13_the_replay_of_logged_changes_calls_no_model_and_sends_nothing`, `test_T13_a_and_b_a_closed_restore_derives_nothing` (row counts only; masked mutation), `test_T16a_U5_every_admitted_registry_without_one_of_its_steps_is_refused` (F-GB77-11).
- **T161 (4):** `test_X21_a_large_hub_takes_its_quarter_and_no_more_in_the_packer` (F-GB77-10), `test_T145_a_removal_after_the_last_read_holds_at_the_release` (reads setup only, `tests/test_increment16c8b_db.py:456-495`), `test_T145_a_match_that_cannot_be_confirmed_is_not_called_absent` (sound), `test_W75_a_late_build_does_not_answer_for_what_an_earlier_one_judged` (sound), `test_RP73_nothing_is_written_behind_a_last_entry_that_no_longer_reads_well` (sound).
- **T164 (2):** `test_W90_R4_the_backfill_of_mentions_opens_no_deleted_note` (F-GB77-12), `test_W90_R4_a_removal_after_a_takeover_waits_for_the_daemon_that_still_lives` (F-GB77-12).
- **Lead step 02 (3):** `test_p79_index_requests_bind_ordinary_writes_and_replay_before_eligibility` (sound), `test_rp79_a_repeat_after_a_restore_queues_the_lost_job_again` (sound for restore, does not cover pre-P79 rows — F-GB77-04), `test_rp79_a_purged_link_bars_no_rendering` (untagged only — F-GB77-12), `test_p79_tag_reaches_an_indirect_rendering_name` (fixed `of_revision` case — sound).

---

## Scope, files read, commands run, not examined

- **Diffs read:** `scratch/changes/01-repairs-after-B76-src.diff`, `02-repairs-of-P79-src.diff`, `03-T164-and-repairs-src.diff`, `04-P80-src.diff`, `05-P84-src.diff`, `06-P81-src.diff`, `07-P90-src.diff`, `09-T161-src.diff`, and headers of `01`–`03` tests diffs.
- **Reports and specs read:** `UPMS_Increment_16c_Boost_{P79_Claude_Review,T164_Report,P80_Report,P84_Report,P81_Report,P90_Report,T165_Report,T161_Report}_2026-12-27.md`; `UPMS_D4_0_86_Amendment_{1_Draft_6,2_Draft_5,3_Draft_5,4_Draft_3,6_Draft_4}_2026-12-27.md` (Amendment 2 tail metadata past ~46 KB not read).
- **Source files read (selected ranges):** `src/upms/{authz,backup,committer,coordination,daemon,deletion,delivery,index,index_jobs,label_index,lifecycle,overview,process,purge,referents,release,restore_command,restore_coverage,scope_controls,archive}.py` and `src/upms/db/migrations/{0001_canonical,0003_restore,0008_lexical,0022_label_outcomes}.sql`.
- **Probes and test files read:** `scratch/probes/test_b77_{mutants,product}.py`, `tests/test_t165.py`, and targeted excerpts of `tests/{test_committer,test_hidden_changes,test_increment16c8b_db,test_increment16c8c_db,test_index_rebuild_db,test_readers,test_recovery_log}.py`. Did **not** open `tests/reference_chunker.py`, `tests/reference_markdown.py`, or `tests/test_reference_chunker.py`.
- **What I ran:** Read-only directory listings, `wc -l`, `grep`, and two short Python import checks (`PYTHONPATH=src python3 -c ...`), both failing with `ModuleNotFoundError: No module named 'psycopg'`. No test modules, suites, daemons, or database probes were executed.
- **Not examined:** Dynamic execution of any test or probe (no `psycopg` in system `python3` inside this folder); `src/upms/README.md` in full; full `08-T165-tests.diff` and `09-T161-tests.diff` bodies; pieces P79 (beyond step 02), P83, P86, P93–P98; Unix-socket paths; real KMS/rclone/model behavior; `tests/test_increment16c8b_db.py` `removed_in_a_search` body below line 495; `src/upms/lifecycle.py` `finish` below line 705.

---

## Closing questions

1. **Material findings:** F-GB77-01 through F-GB77-13 above (five `must`: F-GB77-01, -02, -03, -04, -08, -10 — six `must` items counting F-GB77-10 — wait, to be exact: F-GB77-01, -02, -03, -04, -08, and -10). No subagents or external tools were launched.
2. **Realized results / gate evidence:** No realized results were produced or run, and no gate evidence is prepared. This review is static reading only. Null envelope — examined: the diffs, reports, amendments, and source/test ranges listed above; not examined: runtime execution (missing `psycopg`), PostgreSQL planner/concurrency behavior, Unix sockets, real KMS/rclone/models, full test modules, pieces outside scope (P83, P86, P93–P98), and the three excluded reference chunker files.
3. **Variants evaluated:** None. No code or test files were edited, and no multiple variants were tried.
4. **Judgment on accepted authority:** Searched `workplans/active/` Amendments 1 (draft 6), 2 (draft 5), 3 (draft 5), 4 (draft 3), and 6 (draft 4), plus the P79/P80/P81/P84/P90/T161/T164/T165 reports, for recorded tensions touching writes, state, deletion, backoff, and offers. Could not reach: external issue trackers, other branches/trees, git history, or private deliberations. Found: Amendment 2 draft 5 already records the `index_retry.attempts` mismatch against vote 8c (F-GB77-08); Amendment 4 vote 2a already records that proposed coordination names and old task names may stay (relevant to F-GB77-06); P90 records the D2 §2 vs D4 §10.10 search-key counting tension; T165 notes open wording questions on post-archive suppression and `expand` support text. No new tension against accepted authority was found.
