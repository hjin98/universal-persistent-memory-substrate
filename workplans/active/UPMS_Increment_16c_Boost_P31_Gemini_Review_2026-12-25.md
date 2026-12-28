# Independent Review: when a deletion waits an hour (piece P31)

**Reviewer:** Gemini Helium (cross-family; author is Claude) · **Protocol:** SSDP 7.2.1 · **Date:** 25 December 2026

## Verdict: **PASS**

No finding must be repaired before use: no ratified sentence is broken, and the owner's data and privacy are not put at risk by P31. Two limits belong in `src/upms/README.md` (F-GP31-01, F-GP31-02), and four minor wishes follow.

---

## Answers to the five review questions

### 1. Behavior under D4 0.85 §12.6 (with Amendment 10, draft 3)

- **Preview:** `snapshot` (`src/upms/deletion.py:301-315`) keeps plan-selected deletions, selections naming more than 100 targets, and `reissue_bulk` as bulk; otherwise it collects every scope where the deletion removes at least one readable event, checkpoint (`kind = 'event'`), rendering, or coordination record (including renderings in another scope, even past the preview's `graph.NODES` display room via `chain(derived, removed)`). Key entries, controls, results, releases, and tombstones (including redacted originals via `_LIVE`) are excluded. `preview_page` (`src/upms/deletion.py:484,494-495`) returns `bulk` and `delay_seconds` (`3600` or `0`) and places both inside the signed `confirmation_token`.
- **Re-delivery:** `referenced_preview` delegates to `preview_page` (`src/upms/deletion.py:410-412`), which re-runs `snapshot` and compares `current["digest"] != document["digest"]` both before building the page and in `validate(txn)` before committing the release record (`src/upms/deletion.py:466-473,536`). Because `digest = _digest([effect, _delay(bulk)])`, a change in class or delay yields `preview_changed` without issuing a token.
- **Confirmation:** `Operation.prepare` (`src/upms/deletion.py:727-758`) verifies `bound["bulk"] == (self.kind == "deletion_schedule")` and `fresh["digest"] == bound["digest"]`, then writes `effect_digest` (without delay) and `execute_at = now + DELAY` into the replayable log entry. `Operation.apply_live` (`src/upms/deletion.py:790-807`) judges `digest` again before writing the deletion row. A confirmation cannot commit with a stale class or delay.
- **The hour itself and cancellation:** `purge.py:451-457` only selects `state = 'scheduled' AND execute_at <= clock_timestamp()`. `Operation.apply_live` refuses a due barrier before `execute_at` (`src/upms/deletion.py:800-801`, `revision_conflict`) and refuses a user cancellation at or after `execute_at` (`src/upms/deletion.py:782-783`, `deletion_too_late`). At `execute_at`, `purge.py:619` compares `fresh["effect_digest"] != row["effect_digest"]`, and `Operation.apply_live` checks `judged = "effect_digest"`. An unrelated note added during the hour changes neither `effect_digest` nor the scheduled outcome; a new dependency or changed grant still cancels with `reason_class = "preview_changed"` and stores a fresh preview. If a transient change disappears before `apply_live` cancels, line 785 compares `fresh["effect_digest"] == state["digest"]` and refuses the stale cancel with `revision_conflict`.
- **`--reissue`:** `src/upms/restore.py:1475-1477` passes `reissue_bulk=True` for a previous `deletion_schedule` (or entry with `execute_at`), so `is_bulk` forces `bulk = True` and `delay_seconds = 3600` with a fresh preview, confirmation, and new `execute_at`. A reissued `deletion_barrier` passes `reissue_bulk=False` and is classified anew by `_remains`.
- **Replay after restore:** Post-P31 log entries carry `effect_digest` (without delay) and `execute_at`; `_new_request` (`src/upms/deletion.py:595`) writes `state.get("effect_digest", state["digest"])`. Pre-P31 scheduled log entries omit `effect_digest` and hold `digest = _digest([selected, affected, visible, bindings, True])`, which matches the new `effect_digest` verbatim.
- **Upgrade with a waiting schedule:** A waiting schedule created before P31 already holds `effect_digest = _digest([selected, affected, visible, bindings, True])`, matching post-P31 `fresh["effect_digest"]`. An unconfirmed pre-P31 preview holds the old `digest` format, which differs from `_digest([effect, _delay(bulk)])`, so it fails safely once with `preview_changed`. An in-flight pre-P31 confirmation entry also fails safely with `preview_changed`.
- **Early execution, loss, or ungrounded cancellation:** None found on any path read.

### 2. Removing class from `effect_digest`

`effect = _digest([selected, affected, visible, bindings, True])` (`src/upms/deletion.py:311`) still binds:
1. `selected`: the exact sorted target revision IDs;
2. `affected`: the exact purge unit list from `units()` (including byte-copy renderings, scopes, creation positions, and ingestion HMACs);
3. `visible`: every row shown in the preview (targets, derived units, authored descendants, decision basis citations);
4. `bindings`: `[scope_id, sorted(permission), grant]` for the target scope and every scope of a visible row.

`judged = "effect_digest"` is reached only at `src/upms/deletion.py:803` when `"preview_id" not in state`, `not entry["allocated_ids"]`, `row["state"] == "scheduled"`, and `txn.committed_at >= row["execute_at"]`. Therefore:
- A deletion confirmed as immediate (`bulk = False`) can never hit the `effect_digest` branch.
- A scheduled deletion cannot execute with a different target set, different purged unit set, different visible dependents, or different authority on `selected`'s scope or any visible row's scope.
- `ancestry_truncated` depends only on `len(visible) >= graph.NODES`, so it cannot change when `effect` matches.
- Changing `DELAY` in code during the hour leaves an already-confirmed schedule at its committed `execute_at`, matching Amendment 10 ("After the confirmation of a scheduled deletion they stay as confirmed.").

(For the corner where a readable rendering in another scope `S2` falls beyond `graph.NODES`, see F-GP31-02: it does not let the deletion execute with unconfirmed targets, purge units, or authority on `selected`.)

### 3. Withheld records (D1 F-46.2)

- **Preview answers, class, delay, and errors:** `removed` passes through `_readable`, so a hidden rendering in another scope `S2` never adds `S2` to `touched`. `_remains` filters hidden records via SQL (`restriction_tags <@ tags`, `owner`) and then `_readable`, so hidden records never count as remaining records and never alter `bulk`, `delay_seconds`, `items`, `total`, `ancestry_coverage`, `next_calls`, confirmation, or cancellation. (As D4 §12.6 already states under D-205 B8, a hidden byte-copy rendering of a target still participates in `affected`.)
- **Statement count:** For records withheld by `restriction_tags` or another `owner`, `_population` filters them in PostgreSQL before cursor fetch, so they add no `FETCH` or `_readable` query. The remaining case is an untagged rendering whose source or link is hidden, which passes `_population` and triggers one `FETCH` and one `_readable` set query per 100 such renderings.
- **Time:** PostgreSQL still scans hidden rows in `canonical.record` for the scope; no index restricts the scan to readable rows only.
- **Is the leftover acceptable and stated openly?** Yes as an internal slice limit: callers (CLI and MCP agents) do not observe PostgreSQL wire statements, and the returned answers are identical. It is stated openly in `workplans/active/UPMS_Increment_16c_Boost_P31_Report_2026-12-25.md` §6, **but not** in `src/upms/README.md` (F-GP31-01).

### 4. The field name `delay_seconds`

Amendment 10 draft 3 requires showing the delay and binding it in the token without naming a field. `delay_seconds` is clear, explicit about units (`3600` or `0`), matches `int(DELAY.total_seconds())`, and follows the repository's snake_case naming (`lease_seconds`, `barrier_deadline_seconds`). It fits well.

### 5. New tests, changed tests/fixtures, and mutants

- **Mutant anchors:** `python3 tests/review_mutants.py --check-anchors` reports `2788 mutant definitions, 0 invalid anchors.`
- **All 12 `p31_` mutants (`tests/review_mutants.py:12946-12987`):** Every one introduces the stated fault and would fail its named test by inspection:
  - `p31_a_rendering_is_left`, `p31_a_key_entry_is_left`, `p31_a_hidden_record_is_left`, `p31_hidden_records_are_fetched`
  - `p31_a_new_class_is_not_noticed`, `p31_the_delay_is_not_bound`, `p31_the_delay_is_not_shown`
  - `p31_the_hour_judges_the_class`, `p31_the_hour_ignores_effects_and_authority`
  - `p31_only_the_scope_of_the_targets`, `p31_only_what_the_preview_shows`, `p31_nothing_removed_is_a_whole_scope`
- **Changed test `test_T168_hidden_population_and_survivor_after_two_fetches` (`tests/test_deletion.py:538-564`):** Rewriting the fixture from tagged events to untagged renderings of a hidden source was necessary because `_population` now drops tagged records in SQL. It does **not** demand less than before: it still forces `_remains` past two batches of 100 hidden rows (`late-1001`..`late-1350`, sorted independently of the planner) to find `late-1350` once it becomes a readable event, and `test_p31_W40_hidden_records_cost_no_further_statement` (`tests/test_deletion.py:575-606`) separately checks 350 tagged records add zero statements.
- **Moved mutant `p4_deleted_record_remains` (`tests/review_mutants.py:11580-11582`):** Moving it to `test_p31_W40_the_original_of_a_redaction_is_not_left` (`tests/test_deletion.py:566-573`) makes the test strictly stronger: for a normal deleted record, `_readable` already filtered the tombstone and masked `_LIVE`'s missing `NOT EXISTS`, whereas for a redacted original `_readable` permits inspection and only `_LIVE` excludes it.
- **One minor gap in test coverage:** `test_p31_W40_the_delay_that_was_shown_is_bound` (`tests/test_bulk_delay_db.py:405-415`) checks `preview_changed` and the fresh preview's `delay_seconds` when `DELAY` changes, not the `extra["delay_seconds"]` claim inside the signed token itself (see F-GP31-03). Also no test counts statements for 350 untagged records owned by another principal (see F-GP31-05).

---

## Findings

### F-GP31-01 · Low · **limit to state in the README**
- **Where:** `src/upms/deletion.py:130-159`, `src/upms/README.md:451,462`
- **Concrete case:** A scope holds 350 untagged renderings whose `of_revision` is hidden (or 350 tagged records). In `_remains`, the untagged renderings pass `_population`'s SQL filter and cause 4 extra cursor fetches and 4 `_readable` set queries; for tagged records, PostgreSQL still scans the hidden rows, so database time grows with scope size. Both limits are described in `workplans/active/UPMS_Increment_16c_Boost_P31_Report_2026-12-25.md` §6, but neither appears in `src/upms/README.md` (I-132 or I-143).
- **Basis:** Reasoned from source and report.
- **Smallest repair:** Add one sentence to I-143 in `src/upms/README.md` stating that untagged renderings of a hidden source or link still pass the SQL filter (one set query per 100 in `_readable`) and that scan time still grows with hidden rows in the scope.

### F-GP31-02 · Low · **limit to state in the README**
- **Where:** `src/upms/deletion.py:296-308`, `src/upms/README.md:451`
- **Concrete case:** A deletion of one event in `S1` purges more than `graph.NODES` readable renderings, including one in another scope `S2` that did not fit in `visible`. `chain(derived, removed)` correctly adds `S2` to `touched` so `bulk` is judged on `S2`, and every readable rendering is checked (costing time only past 1,000 entries). However, `bindings` only covers `scope` and scopes appearing in `visible`, so `S2`'s permission/grant is not in `bindings`. Pre-confirmation changes to `S2` that flip `bulk` are still caught by `digest`, and during the hour `affected` still pins the purge of that rendering and `bindings` still pins authority on `selected`'s scope.
- **Basis:** Reasoned from source.
- **Smallest repair:** Note in I-132 / I-143 that judging every touched scope evaluates all readable renderings past the preview's display limit (time cost above 1,000 entries), while `bindings` continues to cover only the target scope and scopes of visible rows.

### F-GP31-03 · Low · **wish**
- **Where:** `src/upms/deletion.py:345-353`, `src/upms/deletion.py:494-495`
- **Concrete case:** `preview_page` writes `"delay_seconds": _delay(document["bulk"])` into `confirmation_token.extra`, but `confirmation()` never reads or validates `extra["delay_seconds"]`. Token binding still holds today because the token is authenticated over `extra` and `Operation.prepare()` checks `fresh["digest"] == bound["digest"]`, which includes `_delay(bulk)`. However, a future bug writing a mismatched `delay_seconds` in `extra` alone would go unnoticed.
- **Basis:** Reasoned from source.
- **Smallest repair:** Check `extra.get("delay_seconds") == _delay(extra["bulk"])` in `confirmation()` (raising `_absent()` on mismatch) and assert `extra["delay_seconds"]` in `test_p31_W40_the_delay_that_was_shown_is_bound`. Keep the field in the token.

### F-GP31-04 · Low · **wish**
- **Where:** `src/upms/cli.py:277-281`
- **Concrete case:** `upms delete` ignores `document["delay_seconds"]` and prints a hard-coded `"for one hour"` with `timedelta(hours=1)`. True today (`DELAY = timedelta(hours=1)`), but would disagree if `DELAY` changed.
- **Basis:** Reasoned from source.
- **Smallest repair:** Drive the CLI message and estimate from `document["delay_seconds"]`.

### F-GP31-05 · Low · **wish**
- **Where:** `src/upms/deletion.py:155-158`, `tests/test_deletion.py:575-606`
- **Concrete case:** `_remains` computes `tags = [tag for tag in authz.TAG_SEMANTICS if authz.tags_allow(caller, [tag])]` and filters with `r.restriction_tags <@ %s::text[]`. This matches `authz.tags_allow` today (both `TAG_SEMANTICS` is empty and `tags_allow` is a per-tag conjunction), but would silently diverge if a future tag predicate depended on combinations of tags. Also, `test_p31_W40_hidden_records_cost_no_further_statement` exercises 350 tagged records, not 350 untagged records owned by another principal when `"r" not in others`.
- **Basis:** Reasoned from source.
- **Smallest repair:** Add a one-line comment in `_remains` stating the per-tag independence assumption, and optionally add an owner-withheld case to the statement-count test.

### F-GP31-06 · Low · **wish**
- **Where:** `src/upms/restore.py:1480`
- **Concrete case:** The internal dict returned for a `--reissue` deletion spreads `preview.result["preview"]`, which contains `bulk`, `digest`, and `effect_digest` but not `delay_seconds`. The CLI follows up with `delete_preview(preview_ref=...)`, which routes through `preview_page` and includes `delay_seconds`, so user-facing output is unaffected.
- **Basis:** Reasoned from source.
- **Smallest repair:** Leave as is unless another caller consumes the raw dict, in which case include `"delay_seconds": deletion._delay(preview.result["preview"]["bulk"])`.

---

## Code that can go

- The `population` parameter of `is_bulk(selection, targets, population)` at `src/upms/deletion.py:67-69`: production always passes `None` (`src/upms/deletion.py:301`). Removing it would only need updating `tests/test_deletion.py:68-72` and the anchor of `p24_copies_counted_as_named` in `tests/review_mutants.py:12759`.

---

## What I read, ran, and did not examine

- **Files read:** `scratch/P31.diff`, `workplans/active/UPMS_Increment_16c_Boost_P31_Report_2026-12-25.md`, `src/upms/deletion.py`, `src/upms/purge.py` (lines 450-480 and 580-660), `src/upms/authz.py` (lines 1-450), `src/upms/rendering.py` (lines 1-100), `src/upms/committer.py` (lines 565-620), `src/upms/logged.py` (lines 170-320), `src/upms/restore.py` (lines 1460-1550), `src/upms/daemon.py` (lines 1430-1480), `src/upms/db/migrations/0016_deletion.sql`, relevant lines of `src/upms/cli.py`, `src/upms/db/migrations/0001_canonical.sql`, `src/upms/README.md`, `tests/test_bulk_delay_db.py`, `tests/test_deletion.py` (lines 360-470 and diff hunks), `tests/review_mutants.py` (diff hunks, `p14_first_fetch_only`, `p4_*`, and `p31_*`), `workplans/active/UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md`, `workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md`, `workplans/active/UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md`, `workplans/active/UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md`, `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (§§12.1-12.6, 13.1-13.2, 14.4, 24), `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (T84, T153, BULK-1, T168, D2-status, X11, Q3-9), `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (around F-46), and targeted greps of the Amendment 1-6/8/9 ratification records, Sol reviews of Amendments 9/10, and `history/SEMANTIC_EVOLUTION.md`.
- **Commands run:**
  - `python3 tests/review_mutants.py --check-anchors` → passed (`2788 mutant definitions, 0 invalid anchors`).
  - One short `python3 -c` probe attempting to import `upms.deletion` → failed with `ModuleNotFoundError: No module named 'psycopg'`.
  - Directory listings and targeted `grep` commands inside the workspace.
- **Not examined / not run:** No test modules, test suites, database-backed probes, Unix-socket processes, restores carrying a waiting P31 schedule, load/timing benchmarks, or real multi-principal deployments. `src/upms/deletion.py` and `src/upms/purge.py` were not executed; all findings are reasoned from source.

---

## Required closing answers

- **Material findings (including from tools/agents launched):** Six Low findings above (F-GP31-01 and F-GP31-02 are limits to state in `src/upms/README.md`; F-GP31-03 to F-GP31-06 are wishes). No High or Medium findings, no "must be repaired before use" findings, and no `SERIOUS CHALLENGE`. No subagents were launched.
- **Realized results / gate evidence and null envelope:** This review did not produce or run product tests, mutants, or gate evidence; it only reviewed source/diffs and ran the mutant anchor checker. **Examined:** `scratch/P31.diff`, `src/upms/deletion.py`, the changed line and caller in `src/upms/purge.py`, directly related paths in `authz.py`, `rendering.py`, `committer.py`, `logged.py`, `restore.py`, `daemon.py`, `cli.py`, the SQL schema for `canonical.record` and `canonical.deletion`, the P31 tests, and mutant anchors. **Not examined:** live database execution, Unix-socket daemons, restore end-to-end execution with waiting P31 schedules, PostgreSQL query plans/timings, and tests outside the P31 diff.
- **More than one variant evaluated?** No. One merged implementation (P31) was reviewed against the ratified texts, with no edits or post-result variants.
- **Recorded tensions against accepted authority:** I searched `workplans/active/UPMS_D4_0_85_Amendment_9_10_Sol_Review_*.md`, `workplans/active/UPMS_D4_0_85_Amendment_9_Sol_Review_*.md`, the Amendment 1-6, 8, and 9 ratification records, and `history/SEMANTIC_EVOLUTION.md` for `SERIOUS CHALLENGE` or tensions mentioning `F-46`, `R-12`, `W-40`, `delay_seconds`, `12.6`, `bulk`, or `whole scope`. I could not reach anything outside this disposable export (such as Git history or external trackers). **Found:** F-A9-20 and F-A9-35 (both closed in Amendment 10 draft 3, Sol reviews 3 and 4) and F-A9-03 (the withdrawn delete-and-re-save advice for long redactions, unrelated to P31 code). No open tension or challenge against D-221 Q1, R-12, W-40, or D1 1.22 F-46.2 was found.
