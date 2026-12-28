# Review of P76, P77, P78 and the lead's repairs (GB71)

Governing protocol: SSDP 7.2.1. Reviewer: Gemini Helium (independent outside reviewer; Claude wrote P76, P77 and P78). Authority in force: D4 0.85 and evidence 1.89 with Amendments 1 to 23 and 25 to 28 (27: part A only). Subject: the disposable merged export F162 (no `.git`). Proposed drafts under `scratch/drafts/` were treated only as reading aids.

## Verdict: **NO-PASS**

One **must** finding remains (**F-GB71-01**): the lead's `index_jobs._unused` repair omits the table being written, so reusing a `request_id` on a *different* scope in the same table (`canonical.index_rotation` or the same tier's `*_rebuild` queue) bypasses `idempotency_conflict`. P76, P77, P78, and the other lead repairs hold, with the limits and wishes noted below.

---

## Summary by brief question

1. **P77 (F-B69-06, -07, -08, -11, -12, -13, last part of -02).**
   - **-08 (`_missing` with `sweep=True`, `src/upms/index_jobs.py:497-516`):** Treating a failed span's age as its `retry_at` prevents starvation of both failed texts and fresh notes under normal progression: only finitely many notes committed before `retry_at` can precede a due retry in the sweep, and once `note.committed_at >= retry_at` the sweep pulls due retries ahead of `note.position` in position order (so older positions go first even if `retry_at` ties or is crowded). Fresh notes cannot starve behind a crash-looping file because backoff pushes `retry_at` forward and the regular lane keeps fresh work first. D4 §16 requires sweeping "by age" without specifying commit age versus retry-eligibility age; D2 1.18 itself is not in this export, so I note that dependency as **F-GB71-02 (limit)**.
   - **-06 (`barred_units`, `src/upms/index_jobs.py:119-129`, `src/upms/e2.py:29-38`, `src/upms/scope_controls.py:120-125`):** For new, rebuilding, merging, and in-flight parts, a barred text or a declaration's barred referent name cannot enter a part of any scope after the tag is committed. `scope_controls.py` withdraws staged parts via `_affected` in every affected scope where `barred(tier, [tag])` holds and fences all contributing scopes (even before a segment exists), causing any in-flight batch to fail `_check_barrier` at publish. `barred_units` checks a record's own tags plus its rendering's `of_revision` and `edit_link_refs` (and cross-scope `of_revision` for tier `A`). Two limits stay open (**F-GB71-03**): already-published parts retain tagged entries until rebuild/merge (filtered by readers per D4 §9.2), and `e2.py` checks only `d.referent_ref`'s own tags.
   - **-07 (`src/upms/purge.py:298-310`):** Closed. When `row["purged_position"] is not None`, `_step` takes the worker locks of all scopes in `row["barrier_cutoff"]`, runs `drop_bodies`, and if `any(dropped)` keeps the deletion out of `purged_live`, advances `purged_position` to `txn.position`, and marks standby `pending` until a later step sees zero dropped bodies.
   - **-11 (`src/upms/deletion.py:650`):** Closed. `analysis=True` omits `tier == "A"` segments from invalidation while keeping the scope-wide send fence.
   - **-12 (`src/upms/index.py:436-441, 725`, `src/upms/index_jobs.py:470`):** Closed. `pruned_matches` calls `crypto.check()` before returning `True`.
   - **-13 (`src/upms/similarity.py:386-392`):** Closed. `queue_rewrite` inserts `a_cleanup` and `a_rewrite` per `(home, part)` for every affected scope from `_affected`.
   - **-02 (last part, `src/upms/index_jobs.py:1340`):** Closed. The partial-rebuild proof enters `self.committer.reading({seg.scope})` before `self._snapshot()`.
   - **`analyzer._PIECE` (`src/upms/analyzer.py:28, 99-110`):** Matches grapheme-by-grapheme normalization on 12 edge cases checked (CRLF, LF, CR, combining marks, ASCII boundaries, null and `0x7f`).

2. **P78 (F-B69-01, -02, -03, -04, -05, -10).**
   - **-03 (cut page):** **The author is right** about the withdrawn shared `scope_hub` key. `partial_page` (`src/upms/overview.py:1040-1043`) always packs `detail="index"`. In `events()` (`src/upms/overview.py:553-563`), `hub_storage.read_event` fills only `fields["excerpt"]` (and `availability="payload_unavailable"` on failure); `Line.public("index")` (`src/upms/overview.py:157-177`) drops `excerpt`, so no text opened with `scope_hub` enters the cut page. Records whose own source, cited record, key, action, or conflict peer was withdrawn are dropped by `compact()` (`src/upms/overview.py:772-785`), because `Relationships.project` (`src/upms/coordination.py:1048-1053`) adds those peers and keys to `line.sources`, which feeds `view.used`.
   - **-03 (vector body copy, `src/upms/similarity.py:307`):** Closed. `crypto.uses(segment.identity)` runs before `cache.get`.
   - **W-55 (`record_coordination` yielding to a removal, `src/upms/coordination.py:455-482, 745-818`):** **The committed record cannot silently differ from what the caller agreed to.** Across `wait_for_barriers()`, `_record_prepared` keeps only `semantic` (a `frozenset` of revision IDs) and `compared` (digests and missing IDs). In its turn, `_offer` re-checks `label_index.stored(...)` (retrying on `_ComparisonChanged`), re-reads `_open_rows`, and re-checks `label_index.permitted`; the second branch re-opens the stored offer inside `_admit_offer` and re-checks `_target` and `expected_revision`.
   - **`purge.py:_execute` (`src/upms/purge.py:730-735`):** **Limit**, not a must (**F-GB71-04**). `deletion._fresh` reads metadata only, opens no key or payload, and releases nothing; only the boolean `changed` leaves line 735.
   - **-01 (`src/upms/committer.py:140-145`, `src/upms/deletion.py:424-434`, `src/upms/coordination.py:892-905`):** Closed. `CommitResult.__post_init__` replaces opened `preview`, `fresh_preview`, and `offer` dicts with `result_id`; delivery re-opens them under `committer.reading()`.
   - **-02 (`src/upms/daemon.py:2719-2765, 3186-3189`):** Closed. `hand_over` checks `_check_barrier` and `crypto.admit()` at each frame admission, aborts a partial frame on failure, and keeps `holding` through transmission.
   - **-04 (`src/upms/committer.py:863-870`, `src/upms/daemon.py:1607-1609`):** Closed. Terminal outcomes are proved on KMS/key outages and preserve request binding.
   - **-05 (`src/upms/restore.py:1587-1595, 1685-1710`, `src/upms/crypto.py:403-416`):** Closed. Each step carries its own proof via `crypto.answering`.
   - **-10 (`src/upms/overview.py:962`):** Closed. Redundant `cache.attempt()` wrapper removed.

3. **P76 (`src/upms/barrier_times.py`, `committer.py`, `daemon.py`, `logged.py`, `purge.py`, `restore.py`).**
   - Covers all 9 daemon barrier operations (`correct`, `redact`, `delete_confirm`, `add_restriction_tag`, `suppress`, `set_permissions`, `set_scope_config`, `set_session_grant`, `restore_resolve`) plus `scheduled_deletion`.
   - Logs only `kind`, `outcome` (`"acknowledged"`, `error.code`, or `"internal_error"`), and rounded second counts or `"null"` (`total`, `waiting`, `writing`, `fence`). No content, identifiers, keys, or query text appear.
   - The 73 lines in `barrier_times.py` are justified by keeping the 5 caller modules uncluttered; inlining `waiting`/`turn` would save only ~15–20 lines with noisier call sites. Minor note on `purge.py:769` overwriting `times.cleared` (**F-GB71-06**).

4. **Lead's repairs (`4-lead.diff`, `5-lead-later.diff`).**
   - `daemon._error_reply` (`outage` clause and `LOG_WRITERS`, `src/upms/daemon.py:973-976, 2515-2516`): Closed. Covers all six F-RP74-01 operations plus `deletion_outside_answer`, and removes `_outage_reply` and redundant checks.
   - `_acknowledge(form=...)` for `explain_access` (`src/upms/daemon.py:1586-1607, 2085-2098`): Closed. Propagates `EnvelopeTooLarge` on `acknowledge` so the `envelope_only` fallback runs.
   - `recovery_log._held` and `reconcile` (`src/upms/recovery_log.py:456-517`): **Sound.** It cannot join two incompatible histories (every appended frame must pass HMAC verification under `key` and match exact `position` and `previous_digest`, followed by full `authenticated_prefix` verification) and cannot drop an authenticated entry a caller was told about (breaks followed by authenticated entries outside `longest` raise `PositionConflict`; missing entries below `known` raise `LogError`). Verified with 8 pure-Python cases below.
   - `retry_replica` (`src/upms/logged.py:755-765`): Closed for F-GB70-03 when `log_copy` is reachable. Minor edge when `startup_pending` and `repair_needed` are both true with `log_copy is None` (**F-GB71-05**).
   - `index_jobs._unused` (`src/upms/index_jobs.py:755-783, 844-860`): **Incomplete — see F-GB71-01.**
   - `refsize.py` notices (`src/upms/refsize.py:58-77`): Closed. Catches `ImportError` and names `ENCODING_SHA256`.
   - `pyproject.toml` dependencies: Closed. All 8 added dependencies match `probes/gate0/pip-freeze.txt`.

5. **The join.** P76, P77, P78, and the lead's repairs compose cleanly across `committer.py`, `daemon.py`, `logged.py`, `restore.py`, `deletion.py`, `purge.py`, and `similarity.py`. In `daemon._refusal`, P78's `crypto.late(e)` runs before P76's `barrier_times.mark("refused", e.code)`, so logged outcomes match the proved/late refusal code. In `committer.py`, `commit()` stays inside `times.measured()` and `commit_bound()` enters `barrier_times.turn(self._commit_lock)`. No semantic conflict was found at the join.

6. **Code that can go.** Listed in **F-GB71-07**.

---

## Findings

### F-GB71-01 · **must** · Medium · `src/upms/index_jobs.py:778, 854`
`rotate` and `queue` omit the table they are writing when calling `_unused`, so reusing a `request_id` on a *different* scope inside the same table fails to return `idempotency_conflict` (D4 §6.2).

- **Concrete cases:**
  1. `rotate(scope_A, R)` commits a row in `canonical.index_rotation`. Calling `rotate(scope_B, R)` misses line 774 (`AND scope_id = %s`), misses `_unused` (which receives only the three `rebuild` tables), and inserts a second rotation row under `R` because `canonical.index_rotation` has `PRIMARY KEY (tenant_id, scope_id, request_id)` (`src/upms/db/migrations/0039_index_rotation.sql:22`).
  2. `queue(scope_A, R, tier="E1")` inserts `R` into `serving.e1_rebuild`. Calling `queue(scope_B, R, tier="E1")` misses line 851 (`AND scope_id = %s`), misses `_unused` (which receives `canonical.index_rotation` and the *other* two tiers), and hits `ON CONFLICT DO NOTHING` on line 859 because `serving.e1_rebuild` (and `e2_rebuild`, `a_rebuild` via `LIKE`) has `request_id text PRIMARY KEY` (`src/upms/db/migrations/0008_lexical.sql:35`, `0009_rendering_e2.sql:31`, `0020_similarity.sql:22`). Direct callers of `queue` get silent success; `daemon.py:2372-2373` then calls `request_status(scope_B, R, "E1")`, which raises `not_found_or_unauthorized` instead of `idempotency_conflict`.
- **How established:** **Reasoned** from `src/upms/index_jobs.py:755-783, 844-860, 924-930`, `src/upms/daemon.py:2372-2373`, and the migration schemas.
- **Smallest repair:** Because both `rotate` and `queue` return early on a same-scope replay before calling `_unused`, have `_unused` check all four tables (`canonical.index_rotation` and all three `table(t, "rebuild")`).

### F-GB71-02 · **limit** · Low · `src/upms/index_jobs.py:497-516`
The sweep uses `retry_at` as a failed span's age (`due <= (SELECT committed_at FROM canonical.record WHERE revision_id = %s)`), not the record's original `committed_at`. This prevents starvation under both sustained fresh arrivals and repeated worker-ending failures, and avoids the single-scope regression P77 reported. However, accepted D2 1.18 §8 item 2.4 is not present in this export, so I could not verify directly whether D2 defines "by age" as commit age or eligibility age.

- **Concrete case:** A failing span at position 1 with `retry_at = T_r` waits behind fresh notes with `committed_at < T_r`, and runs ahead of any fresh note with `committed_at >= T_r` (once prior notes are processed or moved to `index_retry`).
- **How established:** **Reasoned** from `src/upms/index_jobs.py:497-545`, D4 0.85 §16, and evidence 1.89 X6.
- **Smallest repair:** Confirm the "age = eligibility time" reading with the D2/D4 owner if strict commit-age ordering in the sweep is desired.

### F-GB71-03 · **limit** · Medium · `src/upms/index_jobs.py:119-129`, `src/upms/e2.py:32-36`, `src/upms/scope_controls.py:120-125`
Two limits remain after P77's `barred_units` fix:
1. A tag committed *after* a part is already `published` leaves the tagged entry (or declaration referent) in that published part until a rebuild or merge (`scope_controls.py` withdraws only `building` parts). Readers filter it per D4 §9.2.
2. `e2.py:32-33` checks only the `restriction_tags` of `d.referent_ref` itself, not `barred_units` (so if a declaration points to a rendering whose own `of_revision` is barred, the rendering's identity is not stripped from `E2`).

- **How established:** **Reasoned** from the cited source lines and `src/upms/capture.py:865`.
- **Smallest repair:** Keep (1) documented as a known limit unless immediate published-part rewrite is ratified. For (2), if a rendering's identity must also be barred in `E2` when its source is tagged, call `barred_units` on declaration `referent_ref` values in `index_jobs.py:1229`.

### F-GB71-04 · **limit** · Low · `src/upms/purge.py:730-735`
`_execute` computes `fresh = deletion._fresh(...)` outside `self.committer.reading()` and keeps the `fresh` dict bound in the local frame across `self.ops.run(...)` on line 744. Because `deletion.snapshot` reads only metadata (identities, scopes, kinds, ownership, tags), opens no key or payload, and never returns `fresh` to a caller, this leaks nothing and is a limit rather than a must.

- **How established:** **Reasoned** from `src/upms/purge.py:730-745` and `src/upms/deletion.py:255-300, 715-721`.
- **Smallest repair:** Wrap lines 731-735 in `with self.committer.reading():` (before `self.ops.run`, not around it) and `del fresh` immediately after computing `changed`.

### F-GB71-05 · **limit** · Low · `src/upms/logged.py:755-765`
In `retry_replica`, if `self.replica.active`, `self.replica.startup_pending`, and `self.log.repair_needed` are all true while `self.replica.log_copy is None`, line 756 sets `copy = None`, skips `reconcile_offsite`, and calls `_finish_pending_disable()` (which can raise `LogError` via `self.log.entries()`) before line 764 can raise `rl.CopyUnavailable`.

- **How established:** **Reasoned** from `src/upms/logged.py:755-769`.
- **Smallest repair:** If `self.replica.startup_pending and self.replica.log_copy is None`, raise `rl.CopyUnavailable` before `_finish_pending_disable()`.

### F-GB71-06 · **limit** · Low · `src/upms/purge.py:769`, `src/upms/logged.py:444`, `src/upms/barrier_times.py:38`
For a `scheduled_deletion`, `logged.py:444` marks `times.cleared` inside `_execute`, but `purge.py:478` keeps `times` in `self._times` because `times.committed` is set; on a later tick `_live_step` runs `deletion.finish(timeout=0)` (which writes `barrier_ack_at`) and overwrites `times.cleared = monotonic()` directly. That truthfully measures through `barrier_ack_at`, making the earlier mark in `_execute` unused for `scheduled_deletion`. Also `barrier_times.py:38` subtracts `self.waited` without `or 0.0` (safe today because every barrier enters `turn(...)` before committing).

- **How established:** **Reasoned** from `src/upms/purge.py:466-481, 756-771`, `src/upms/logged.py:444`, and `src/upms/barrier_times.py:38`.
- **Smallest repair:** Document in `barrier_times.py` that `scheduled_deletion`'s `fence` ends at `deletion.finish`, and use `(self.waited or 0.0)` at `barrier_times.py:38`.

### F-GB71-07 · **wish** · Low · Removable code
- `src/upms/db/migrations/0039_index_rotation.sql:19-20`: columns `e1_epoch` and `e2_epoch` of `canonical.index_rotation` have no runtime readers or writers (requires a forward migration; preserve historical migration and `src/upms/db/recorded_schema.json`).
- `src/upms/logged.py:188-190`: `_settle(self, request_id: str | None)` ignores `request_id` and only calls `self.log.settle()`.
- `src/upms/daemon.py:865`: `inst is not None` check in `handle` is redundant.
- `src/upms/discover.py:146`: `narrowed is None` branch is unused by production callers (noted previously in B70).

- **How established:** **Reasoned** from grep across `src/upms/`.
- **Smallest repair:** Clean up in a routine tidy-up pass; drop the unused columns only via a forward migration.

---

## Scope: files read, commands run, and not examined

- **Reports, reviews and diffs read:** P76, P77, P78 reports; B69 Sol review; P74 and P75 Claude reviews; P68R/P73/T154 Gemini review (B70); P55D report; product diffs extracted from `scratch/1-P76.diff`, `scratch/2-P77.diff`, `scratch/3-P78.diff`, `scratch/4-lead.diff`, and `scratch/5-lead-later.diff`.
- **Authority files read:** `workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md`, `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md`, `UPMS_Owner_Ratification_D4_0_85_Amendment_27_2026-12-26.md`, `UPMS_D4_0_85_Amendment_27_Draft_3_2026-12-26.md`, and targeted grep hits in `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md`, `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md`, and `scratch/drafts/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md`.
- **Source, schema and test files read:** `src/upms/analyzer.py` (via diff), `barrier_times.py` (via diff), `committer.py`, `coordination.py`, `crypto.py`, `daemon.py`, `deletion.py`, `e2.py`, `hub_storage.py`, `index.py` (via diff), `index_jobs.py`, `label_index.py`, `logged.py`, `overview.py`, `purge.py`, `recovery_log.py`, `refsize.py`, `release.py`, `restore.py` (via diff), `scope_controls.py` (via diff), `similarity.py` (via diff); `pyproject.toml`, `probes/gate0/pip-freeze.txt`, `src/upms/db/migrations/0001_canonical.sql`, `0008_lexical.sql`, `0009_rendering_e2.sql`, `0020_similarity.sql`, `0039_index_rotation.sql`; `tests/test_hidden_changes.py` (cut-page tests).
- **Commands run:** directory listings, targeted `grep` searches, and two short standalone pure-Python probes (no database, no daemon, no test suite, no network):
  1. `analyzer._PIECE` vs `_GRAPHEME` on 12 edge-case strings (all matched).
  2. `recovery_log._held` and `reconcile` across 8 cases in temporary directories: cross-recovery (`C1`), distinct fork (`C2`), both corrupt 3 with valid 4 (`C3`), distinct conflicting 4s after corrupt 3 (`C4`, `C4b`), off-site corrupt 4 with valid 5 (`C5`), `known=5` cross-recovery (`C6`), and `known=5` with position 4 corrupt in both copies (`C7`). All behaved safely (`PositionConflict` or `LogError` on conflicts/gaps; exact 1..5 recovery on `C1`, `C5`, `C6`).
- **Not examined:** test modules or suites (machine busy), PostgreSQL-backed execution, Unix-socket paths, real KMS/archive/standby providers, `ops-draft/upms-luks.sh`, full 10 MiB timing runs, D2 1.18 package text (not present in this export), and unrelated areas of `src/upms/`.

---

## Closing statements

- **Material findings.** F-GB71-01 to F-GB71-07 above (one must: F-GB71-01; five limits: F-GB71-02 to -06; one wish: F-GB71-07). No other agents were launched. No SERIOUS CHALLENGE to ratified text was raised.
- **Realized results and null envelope.** This review ran two synthetic pure-Python probes (`analyzer._PIECE` edge cases and `recovery_log._held`/`reconcile` cases) and inspected author-reported runs; it produced no gate evidence and ran no test modules. Null envelope: examined the files and two in-process probes listed above; excluded DB-backed execution, Unix-socket paths, real providers/disks/suspend, owner data, performance measurements, and scientific results.
- **Variants.** The `recovery_log._held` probe exercised 8 synthetic corruption/fork configurations against one unmodified product state (F162); the `analyzer._PIECE` probe compared old and new regexes on 12 edge-case strings. No product edits or held-out data were used. Lineage: F159 → F160 → F161 → F162.
- **Accepted authority tensions.** Searched `workplans/active/` and `history/SEMANTIC_EVOLUTION.md` for recorded tensions (`F-D122-01`, `F-W26-01`, `F-D207-R3-01`, `F-A20-23`, `W-55`, `R15`, `2.4`). Could not reach: Git history (no `.git`), the D2 1.18 package itself, other branches, hosted issues, private deliberations, or unexported probe logs. Found: existing open editorial/routing debts (`F-D122-01`, `F-W26-01`, `F-D207-R3-01`) remain as previously recorded; no new contradiction against accepted D1/D2/D3/D4 text was found.
