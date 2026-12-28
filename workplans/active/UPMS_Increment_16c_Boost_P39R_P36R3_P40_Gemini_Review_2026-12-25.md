# Review: P39R, P36R3, and P40

SSDP 7.2.1 · Outside review by Gemini Helium · Claude wrote the code and tests.

| Subject | Verdict |
| --- | --- |
| 1. `scratch/P39R.diff` (repairs for F-GP39-01 to -07) | **PASS with repairs** |
| 2. `scratch/P36R3.diff` (acceptance tests; report `UPMS_Increment_16c_Boost_P36R3_Report_2026-12-25.md`) | **PASS** |
| 3. `scratch/P40.diff` (W-45 test and F-P40-01 repair; report `UPMS_Increment_16c_Boost_P40_Report_2026-12-25.md`) | **PASS with repairs** |

All three pieces are well targeted. No stored answer is replaced or lost by `P39R`, no worker can block on stderr inside `Guard._watch`, and no late fence check can pass as in time. `P36R3` closes the P36R2 test blind spots without weakening its checks (save two documented exceptions in `test_upgrade_serving.py`). `P40`'s `queue_rewrite` repair matches the old query's result set on every valid row, but `deletion._affected_segments` still scans `canonical.rendering` and `canonical.declaration` without indexes, and `capture._quota` still scans all four payload tables twice per save.

---

## Subject 1: `scratch/P39R.diff` — **PASS with repairs**

### Answers to the brief's questions

- **Does every reply say only what is established?** Mostly yes. `_undecided` (`src/upms/logged.py:332-336`) strips `outcome` whenever `entry["position"] not in self.log.resolved()` and preserves the caller's `request_id` on errors carrying `pending=True` (fixing both halves of F-GP39-01). `restore.py:1057-1060` converts `rl.CopyUnavailable` into `recovery_log_unavailable{pending: True, request_id: None}`. `restore.py:1476-1477` strips `disposition` before adding `resolution="committed"`. One gap remains in `restore._finish_reissue` (**F-GP39R-02**).
- **Is a stored answer ever replaced or lost?** No. None of the edits in `P39R.diff` overwrite or delete idempotency rows or log entries.
- **Can a worker outlive its parent?** Not through anything touched here. `Guard._watch` (`src/upms/worker.py:137-145`) now suppresses `OSError`/`ValueError` on `ended.register(...)` and calls `os._exit(FENCED_EXIT)` unconditionally without `_say("fenced")`, and `Guard.admit` (`src/upms/worker.py:127`) suppresses errors from `self._conn.close()`. Parent-death cleanup (`src/upms/process.py:21-24`, `prctl(PR_SET_PDEATHSIG, SIGKILL)` plus `os.getppid() != parent`) and supervisor `finally:` kills (`src/upms/worker.py:986-989`) remain in place. Only the pre-existing fd-2 fallback in `_end` remains (**F-GP39R-04**).
- **Can a check that was late count as in time?** No. `look()` (`src/upms/release.py:711-713`) captures `time.monotonic()` *after* `_blocking(...)` returns, so any check whose database answer came after `deadline` has `seen > deadline` and fails `seen <= deadline` (`src/upms/release.py:751`). Every `_blocking` call in `_wait` goes through `look()`, and if the caller already timed out during a pause after an in-time clear look, `timed_out` forces `"failed"`.
- **README limits.** `src/upms/README.md` I-50 accurately records F-GP39-03 and F-GP39-04. (Note: `P39R.diff` also carries two unrelated hunks in `I-118`/`I-119` from snapshot diffing; nothing looked broken there.)

### Findings

#### F-GP39R-02 · must be repaired before use · Medium
- **Where:** `src/upms/restore.py:1535-1541` (related pre-existing lines: `src/upms/deletion.py:857`, `src/upms/daemon.py:1492-1496`)
- **Problem:** Two defects in `_finish_reissue`:
  1. `with in_force(**stands, status="serving_blocked"):` hardcodes `"serving_blocked"` around `deletion.seal_pending_receipt(...)`, and `deletion.finish(...)` returns `"serving_blocked"` even when its SQL `CASE WHEN missed_target THEN 'purge_failed' ELSE 'serving_blocked' END` (`src/upms/deletion.py:854-856`) actually wrote `'purge_failed'`. On a retry of a reissued deletion that already moved past `"requested"` (e.g. `"purge_failed"` or `"complete"`), `_finish_reissue` also enters `seal_pending_receipt` unconditionally (unlike `daemon.py:1492`, which checks `receipt.get("status") == "requested"`).
  2. When `result.result` comes from `committer.open_outcome` after a lost/deleted result record (`{"result_missing_since_restore": ...}`, `{"result_missing": ...}`, or `{"outcome": "committed", "result_content_deleted": ...}`), indexing `result.result["deletion_id"]` and `result.result["status"]` raises `KeyError` (`deletion_id` was pre-existing; `status` is new).
- **Concrete case:** A reissued `deletion_barrier` commits with `status="requested"`, `deletion.finish` transitions `canonical.deletion` to `'purge_failed'` because `missed_target` is true, and then `seal_pending_receipt` hits a KMS outage. The caller receives `payload_unavailable{reason: "kms", outcome: "committed", deletion_id: "d", status: "serving_blocked", resolution: "committed"}` — reporting the wrong status.
- **How found:** Reasoned from code.
- **Smallest repair:** Have `deletion.finish` return the actual stored `state` (`RETURNING state` on the `UPDATE`), guard `seal_pending_receipt` in `_finish_reissue` like `daemon.py:1492` (or use `status = deletion.finish(...)` when `result.result.get("status") == "requested"` and `result.result.get("deletion_id")` is present), and add a test case for `missed_target` / already-finished status and a missing receipt.

#### F-GP39R-01 · wish · Low
- **Where:** `src/upms/logged.py:467-469`, `213-214`, `292-298`
- **Problem:** `_stored` still calls `self._resolve(entry, request_id=None, receipt=False)` before comparing `bytes(row[0]).hex() != binding["request_digest"]`. In the normal path `_pending_for` at line 213 catches a digest mismatch first (so `test_session_capture.py` passes and `outcome` is never leaked). In the narrow admission race (`logged.py:292-298`), where another caller inserts the log entry and commits a row between line 213 and line 292, `_stored` still runs `_resolve` on that entry before `commit_bound` rejects the mismatched digest; `_undecided` strips `outcome`, so nothing about `void` vs `committed` leaks, but a mismatched caller can still trigger `_resolve` or receive `payload_unavailable`/`replica_unavailable{pending: true, request_id: ...}` instead of `idempotency_conflict`.
- **How found:** Reasoned from code.
- **Smallest repair:** Check `bytes(row[0]).hex() != binding["request_digest"]` at the top of `_stored` (or after checking authorization, matching `commit_bound`) before calling `_resolve`.

#### F-GP39R-03 · wish · Low
- **Where:** `src/upms/lifecycle.py:553-554`
- **Problem:** `print(f"upms: publication_failed kind={type(error).__name__}", file=sys.stderr, flush=True)` does not suppress `OSError`. If stderr is closed or a broken pipe, logging the first failure aborts the `retry_publication` loop before retrying later revisions in `self.unpublished` and lets `OSError` escape `_resolve_before` or the staging task.
- **How found:** Reasoned from code.
- **Smallest repair:** Wrap the `print` in `with suppress(OSError):`.

#### F-GP39R-04 · wish · Low
- **Where:** `src/upms/worker.py:79-84`
- **Problem:** Pre-existing `_end` keeps a check-then-blocking-write (`elif select.select([], [2], [], 0)[1]: os.write(2, ...)`) when `_note is None` (unsupervised mode). In supervised mode `_note` is a dedicated pipe carrying ~26 bytes, and `finally: os._exit(REVOKED_EXIT)` guarantees exit on exceptions, so it does not affect normal supervised operation.
- **How found:** Reasoned from code.
- **Smallest repair:** Remove the fd-2 fallback write in `_end` (or set `O_NONBLOCK`).

### Code that can go
- Optionally the `elif select.select([], [2], [], 0)[1]: os.write(2, ...)` fallback in `src/upms/worker.py:81-82`.

---

## Subject 2: `scratch/P36R3.diff` — **PASS**

### Assessment

All four P36R2 findings (`F-B30-03` to `-06`) are cleanly closed, and every new mutant (`p36r3_*`) targets a real failure mode:

- **U4 (`tests/test_upgrade_serving.py`):** `refused()` checks error, status, `result`, `content`, `content_parts`, and `right_id`. `whole()` matches the complete rendering with an anchored `\A...\Z` regex and checks the JSON body has only that record with its full span and no text. `lost_text()` checks agreement between `expand` and `get_history`, and `missing == listed` checks the exact ordered list. `unresolved` is now derived independently from the log before replay rather than from `status`. The `unknown` restore test checks the exact `restore_id` from `upms_meta.restore_state` on `status`, refusals (including `session_open`), `restore_record`, log, and scope containment, plus `proof == 'unproven_acknowledged'`.
  - Two intentional changes to what is asserted:
    1. At `tests/test_upgrade_serving.py:657`, in `test_the_restore_command_before_the_first_start`, when `unresolved` is empty and `copies != "none"`, `correction` uses `survives=None` instead of forcing it to be missing. That stops falsely failing if the archive restores the correction (still demanding all-or-nothing consistency between `expand`, `get_history`, and `missing_references`, while `redaction` right above keeps the strict `survives=True` check for `F-B11-05`).
    2. At `tests/test_upgrade_serving.py:734`, `test_the_restore_command_with_a_log_that_the_owner_does_not_know` leaves `correction`'s presence open (`assertIn(missing, (listed, [*listed, correction]))`), because of `F-P36R3-01`: the docstring of `authz.containment` (`src/upms/authz.py:260`) says "tenant owner's direct entry", whereas `authz.py:265-274, 441-443` and README I-47 check `s.owner` with `principal_kind = 'human'`, and the fixture's second scope is owned by a service. The previous version of that test did not inspect `correction` at all, so nothing regressed. Owner ruling on `F-P36R3-01` remains open.
- **W-37 (`tests/test_large_capture_db.py`):** Compares the full single input dict (`revision_id`, `source_classes`, `payload_bytes`) and `input_coverage`, supplies the expected revision ID at `capture.new_id` with a passing control capture, and asserts `uncertain` precedes `failed` in `ORDER BY commit_position`. Strictly stronger than before.
- **TE-02 (`tests/test_increment16c8d_db.py`):** Parses text rows and checks equality with `body["revisions"]` / `body["evidence"]`, checks `text is None` on the refused hidden history, and checks neither `self.mcp.session_id` nor `"Topic"` appears anywhere in `json.dumps(body)` or `text`. Strictly stronger than before.
- **T17 (`tests/test_increment16c8c_db.py`):** Gives each plain preview its own target, makes the racing pair fresh requests, validates `shown["total"]` and `assertCountEqual` on `shown["items"]`, checks `own_answer` even in `left <= total` batches whenever `status == "complete"` or `confirmation_token` is present, and confirms every completed token (verifying both tokens of a repeated preview return the same `deletion_id`). Strictly stronger than before.

### Findings

#### F-GP39R-05 · a limit to state in the README · Low
- **Where:** `tests/test_increment16c8d_db.py:839`, `tests/test_upgrade_serving.py:328`
- **Problem:** `text_rows()` and `history()` select only lines starting with `{`. A non-JSON line carrying an unexpected `"author":"session:other"` or extra plaintext outside the checked fixture strings would be ignored (though TE-02 checks `self.mcp.session_id` and `"Topic"` across the full `text`, and `whole()` anchors the entire `expand` rendering with `\A...\Z`).
- **How found:** Reasoned from code.
- **Smallest repair:** Note this in the test comment or README (no regression from P36R2).

#### F-GP39R-06 · wish · Low
- **Where:** `tests/test_increment16c8c_db.py:599`
- **Problem:** `self.assertGreaterEqual(len(completed), 7)` checks the number of distinct completed `request_id`s, not specifically that the racing `pair` produced 2 entries in `completed[request]` (in the `total + 200` batch `own_answer` runs on both calls anyway, so `p36r3_repeated_token_unusable` still fails).
- **How found:** Reasoned from code.
- **Smallest repair:** Assert `max(len(tokens) for tokens in completed.values()) >= 2` (or explicitly check the racing pair's request ID has two tokens).

### Code that can go
- None.

---

## Subject 3: `scratch/P40.diff` — **PASS with repairs**

### Answers to the brief's questions

- **Does `similarity.queue_rewrite` find the same segments as before in every case?** Yes for every valid row: `r.revision_id = target`, `ren.of_revision = target`, and `ren.edit_link_refs ? target` map directly to `_affected_segments(..., tier="A")` followed by `if home == scope`, with `s.state IN ('published','building')` and `SEGMENT_REVISION_JOIN` unchanged. `canonical.rendering.edit_link_refs` is `NOT NULL DEFAULT '[]'` (`src/upms/db/migrations/0001_canonical.sql:321`) and existing views already call `jsonb_array_elements_text` on it (`0017_deletion_review.sql:31`). (Note: there is no SQL `CHECK (jsonb_typeof(edit_link_refs) = 'array')` constraint if a corrupted row ever appeared.)
- **Does the work of a save still grow with the store elsewhere?** **Yes**, in two places: **F-GP39R-07** (`deletion._affected_segments` scanning `canonical.rendering` and `canonical.declaration`) and **F-GP39R-08** (`capture._quota` scanning all four payload tables twice per save, and up to four times when the tenant sum exceeds the scope quota).
- **Is `FullForm` fit to decide W-45 when run on an idle host, and are its bounds sensible?** It matches W-45's literal row (online replica disabled, local log on profile disk, 60 matched saves across 100 and 99,940→100,000 records, 2 s limit, observers proved by `background()` control, JSON record written before assertions), with three caveats documented in **F-GP39R-09** and **F-GP39R-10**: `F-ENV` has 0 renderings/declarations and 1 scope with a 64 GiB quota, `disk.startswith("nvme")` rejects LUKS/dm-crypt paths, and `BUSY = 0.05` allows one saturated core (3.1% of 32 threads) while sampling only before/after the saves.

### Findings

#### F-GP39R-07 · must be repaired before use · Medium
- **Where:** `src/upms/deletion.py:606-610, 618`; `src/upms/similarity.py:393`; `src/upms/db/migrations/0001_canonical.sql:301-325`; `src/upms/db/migrations/0031_purge_work.sql:33`
- **Problem:** Moving `queue_rewrite` onto `deletion._affected_segments(..., tier="A")` removes the full join over `canonical.record`, **but** `_affected_segments` still does two O(N) sequential scans on the tenant's tables:
  1. `canonical.rendering` has `rendering_source (tenant_id, of_revision)`, **no** index on `edit_link_refs`, and `OR EXISTS (SELECT 1 FROM jsonb_array_elements_text(edit_link_refs) ...)` forces a sequential scan of every rendering in the tenant (unnesting every `edit_link_refs` array).
  2. `canonical.declaration` has **no** index on `(tenant_id, referent_ref)` — and the `UNION SELECT revision_id, 'E2' FROM canonical.declaration ...` branch runs unconditionally even when `tier="A"` discards every `'E2'` row!
  (Note: W-45 itself sets no growth limit, and `F-ENV` has 0 renderings and 0 declarations, so `FullForm` cannot expose this; annex R13's bounded-work requirement is what this leaves open.)
- **Concrete case:** A store with 100,000 events where most carry declarations or renderings: every `correct` call sequential-scans all `canonical.declaration` rows (only to discard them) and all `canonical.rendering` rows.
- **How found:** Reasoned from code and migration schemas.
- **Smallest repair:** In `_affected_segments`, include the `'A'` branch only when `tier in (None, "A")` and the `'E2'` branch only when `tier in (None, "E2")`; split `of_revision` and `edit_link_refs` into separate indexed lookups (with a GIN index on `canonical.rendering (edit_link_refs)` and a btree index on `canonical.declaration (tenant_id, referent_ref)` if those tables grow).

#### F-GP39R-08 · a limit to state in the README · Medium
- **Where:** `src/upms/capture.py:198-220, 645, 779`; `src/upms/lifecycle.py:218, 299`
- **Problem:** `capture._quota` runs twice on every save (`capture_direct`, `save_note`, `correct`), scanning `canonical.event`, `canonical.coordination`, `canonical.key_registry_entry`, and `upms_meta.lifecycle_stage` each time. If `everywhere + adding > quota` (e.g., another scope pushes the tenant total over this scope's quota), it runs a second full scan per call joining `canonical.event` with `canonical.record` (up to 4 full scans per save). W-45 explicitly separates the sum of used space; `FullForm` sets `quota_bytes = 64 GiB`, so it never hits the second branch.
- **How found:** Reasoned from code.
- **Smallest repair:** Document both the double scan and the per-scope fallback in `tests/README.md` (and note the existing P40 report `F-P40-03`).

#### F-GP39R-09 · a limit to state in the README · Medium
- **Where:** `tests/test_save_work_db.py:350`, `tests/fenv8c.py:13-29`
- **Problem:** `FullForm` fills with `F-ENV`: 10,000 small records (512 B), 90,000 large records (119 KB, ~8 per segment), **0 renderings, 0 declarations**, and 1 scope with a 64 GiB quota. It also runs without the daemon's background loops, real listening socket/peer checks, or `upms init`'s PostgreSQL settings (already noted in the P40 report). So `FullForm` decides W-45's literal row on `F-ENV`, not worst-case small-record segment lists, rendering/declaration scaling (`F-GP39R-07`), or multi-scope quota fallbacks (`F-GP39R-08`).
- **How found:** Reasoned from code.
- **Smallest repair:** State this explicitly in `tests/README.md` next to W-45 (and note that the P40 report predates the `queue_rewrite` edit in `P40.diff`).

#### F-GP39R-10 · a limit to state in the README · Low
- **Where:** `tests/test_save_work_db.py:591-617, 635-645`
- **Problem:**
  1. `unsuitable()` checks `str(facts["disk"]).startswith("nvme")`. On Linux LUKS/device-mapper (`dm-*`) backed by NVMe, `block.resolve().name` is `dm-N` and refuses even the owner's NVMe workstation.
  2. `BUSY = 0.05` over 32 threads equals 1.6 full cores (a single 100% CPU-bound background job is 3.1% and passes as "idle"), and `idle()` checks before the run and before/after each store's saves, not during them. `STALLED = 5.0` (PSI `io` `avg10`) and `FREE_GIB = 45` are sensible.
- **How found:** Reasoned from code.
- **Smallest repair:** Document the bounds' limits (and optionally accept `dm-*` devices whose `/sys/block/<dm>/slaves` resolve to `nvme*`).

#### F-GP39R-11 · wish · Low
- **Where:** `tests/test_save_work_db.py:61, 102, 130, 424-426, 444`
- **Problem:** Four small observer polish items:
  1. `QUEUES = ("serving.a_cleanup", "serving.a_rewrite")` is excluded for all saves, not only corrections.
  2. `_audit` hooks `subprocess.Popen` only, not `os.fork`/`os.posix_spawn`.
  3. `Opens.begin()` registers inotify watches only on shard directories that already exist before the save (existing records' shards are watched; a brand-new shard prefix created mid-save is not).
  4. `finish()`'s `save["sum"]["rows_read"] = save["sum"]["count"] * (visited - (len(out) - save["number"] + 1))` assumes `_quota` takes only the first single-table-sum query (accurate under `F-ENV`'s 64 GiB quota, inaccurate if the second join branch ever executes).
- **How found:** Reasoned from code.
- **Smallest repair:** Restrict `QUEUES` exemption to `kind == "correction"`; note the other three in the module docstring.

### Code that can go
- None required (gating the `'A'`/`'E2'` branches in `src/upms/deletion.py:607-610` removes wasted query work rather than dead code).

---

## Files read, what was run, and what was not examined

- **Files read:** `scratch/P39R.diff`, `scratch/P36R3.diff`, `scratch/P40.diff`; `workplans/active/UPMS_Increment_16c_Boost_P39_P29R3_Gemini_Review_2026-12-25.md`, `UPMS_Increment_16c_Boost_P36R3_Report_2026-12-25.md`, `UPMS_Increment_16c_Boost_P36R2_Sol_Review_2026-12-25.md`, `UPMS_Increment_16c_Boost_P40_Report_2026-12-25.md`, excerpts of `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md`, `UPMS_D4_0_85_Amendment_9_10_Sol_Review_2_2026-12-25.md`, `UPMS_Increment_16c_Acceptance_Map_W22_Revision_2_2026-12-25.md`, `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (via grep); source files `src/upms/logged.py`, `src/upms/release.py`, `src/upms/worker.py`, `src/upms/process.py`, `src/upms/lifecycle.py`, `src/upms/restore.py`, `src/upms/committer.py`, `src/upms/daemon.py`, `src/upms/deletion.py`, `src/upms/similarity.py`, `src/upms/capture.py`, `src/upms/authz.py`, `src/upms/errors.py`, `src/upms/objectstore.py`, `src/upms/index.py` (via grep), `src/upms/db/migrations/0001_canonical.sql` (excerpts and grep across migrations); tests `tests/test_increment16c8c_db.py`, `tests/test_increment16c8d_db.py`, `tests/test_large_capture_db.py`, `tests/test_upgrade_serving.py` (via diff and excerpts), `tests/test_session_capture.py`, `tests/test_save_work_db.py` (via diff), `tests/sizing.py`, `tests/fenv8c.py`.
- **Commands run:** Only read-only `ls`, `grep`, and two short Python scripts printing exact lines to verify citations. No test modules, suites, PostgreSQL clusters, or Unix socket runs were executed (the machine was busy, and no agents were started).
- **Not examined:** Live execution of any test or mutant; PostgreSQL `EXPLAIN ANALYZE` plans; `ops-draft/upms-luks.sh`; Amendment 12 and core Amendment 1 records (not in this copy); anything outside this disposable directory.

---

## Closing answers

- **Material findings (including from any tools or agents launched):** `F-GP39R-01` through `F-GP39R-11` above. All findings were reasoned from the source and schemas; none were reproduced against a live database. No agents were launched.
- **Realized results / gate evidence / null envelope:** Did not produce, run, or review realized runtime results and did not prepare gate evidence. Examined: the three diffs, cited source/test files, migration schemas, and prior review/amendment excerpts listed above. Not examined: live test runs, PostgreSQL plans, Unix sockets, `FullForm` at 100,000 records, idle host timing, daemon background loops, `ops-draft/upms-luks.sh`, or anything outside this disposable copy.
- **Variants evaluated:** None. No files were edited and no variants were run or compared.
- **Accepted authority / recorded tensions:** Searched `workplans/active/` for `W-45`, `F-A9-25`, and `containment`/pilot profile specs; checked the prior `P36R2` Sol review, `P39`/`P29R3` Gemini review, `P36R3` report, and `P40` report. Confirmed the pre-existing open tensions referenced there: `F-P36R3-01` (D4 §14.6 "tenant owner" vs `authz.py:265-274` and README I-47 "scope's owner"), `F-A9-25` (R13 bounded work vs W-45 dropping a growth limit), and the earlier `F-B29-01` / `SC-P36R-01` / `F-B11-05` items. Could not reach Git history, other branches, Amendment 12, core Amendment 1, or external issue trackers because this is a disposable export without Git.

