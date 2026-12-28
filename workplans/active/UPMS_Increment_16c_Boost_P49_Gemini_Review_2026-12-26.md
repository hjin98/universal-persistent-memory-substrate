# Review of piece P49 (overview of a large store, Amendment 16)

**Verdict: NO-PASS** (one `must` finding: `F-GP49-01`; also one `SERIOUS CHALLENGE` against Amendment 16 draft 11 itself: `F-GP49-02`).

Governing protocol: SSDP 7.2.1. Reviewer: Gemini Helium (independent). Author: Claude. Subject: `scratch/P49.diff` (base F77) and `workplans/active/UPMS_Increment_16c_Boost_P49_Report_2026-12-26.md`, reviewed against `scratch/UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` in the F98 tree.

---

## Findings

### F-GP49-01 · must · Medium · Source pages omit the notice page when no citation fits
- **Where:** `src/upms/overview.py:1062-1086` (specifically `raise NothingFits` at line 1085).
- **Ratified text:** Amendment 16 Text C (D4 §11.1): *"Every agent overview or context page, including a genuinely empty page, takes both sentences. … If no permitted item fits on an otherwise content-bearing page, use the notice that would apply to the first permitted item at the unadvanced cursor, or both sentences for an overview or context. Serve that notice with bounded recovery only if it and all required page material fit in both forms."*
- **Concrete case:** An agent session calls `get_overview`, `get_context`, or coordination `expand` with a `source_continuation_token` (or `continuation` on `expand`) and a `max_content` that holds the fixed notice (`NOTICE` or `STATUS_NOTICE`) and required page material (`handle`, `release_record_ref`, `sources: []`, `returned: 0`, `total`, `remaining`, `continuation_token: null`, `marks`, `restore_coverage`) but not 1 source citation plus its continuation token. The loop over `(8, 4, 2, 1)` fails and line 1085 raises `NothingFits` with `page=None`, sending a bare envelope instead of the notice page.
- **All places checked:** Every `raise NothingFits` in `src/upms/` was checked:
  - `src/upms/overview.py:1085` — **breaks the rule** (source walk).
  - `src/upms/overview.py:1350` — passes `page=alone` (ok).
  - `src/upms/overview.py:840` — `partial_page` already tried `candidates = []`, so if that raised `NothingFits` the notice alone would not fit either (ok).
  - `src/upms/coordination.py:928` — passes `page=alone` (ok).
  - `src/upms/history.py:159` — passes `page=alone` (ok).
  - `src/upms/discover.py:615`, `src/upms/reads.py:597` (events/checkpoints only; coordination `expand` routes to `overview.get` at `src/upms/daemon.py:1821`), `src/upms/deletion.py:519` (previews), `src/upms/deletion.py:1306` (`deletion_status`) — no coordination content (ok).
- **Evidence:** Reasoned from reading (no PostgreSQL in this sandbox; `psycopg` is not installed in the system `python3` here).
- **Smallest repair:** Before line 1085, when `"notice" in (view.notices or {})`, build the 0-citation body (`sources: []`, `continuation_token: None`, `returned: 0`, `total: len(sources)`, `remaining: len(sources) - source_offset`, `**marks`) and its text (`DATA_NOTICE`, `*mark_text`), pass it through `notice_page(sizer, bound, (result, text), counts, detail)`, and pass `page=alone` to `NothingFits`. `build_page:812-816` already attaches `recheck` using the displaced line's record-backed sources when `nf.page is not None`.

### F-GP49-02 · limit · High · SERIOUS CHALLENGE (to Amendment 16 draft 11) · Commit cap still looks different from check/time caps on first pages and on matching continuations
- **Where:**
  - First page: `src/upms/overview.py:391-396`, `760` (commit cap serves the last projected state at `cut` with all pages and a continuation) vs `817-840`, `940-952` (check/time caps serve `partial_page` with ≤8 compact lines, no continuation, `earlier_changes: null`, and `retrieval.coverage.reason: "overview_incomplete"`).
  - Later page: `src/upms/overview.py:819-821` (check/time caps always raise `position_unsatisfied{reason: incomplete}`) vs `1043-1049` (commit cap raises `_incomplete()` only when `expected != actual`).
- **Concrete case:**
  - On a first page: 1,001 eligible commits beyond the watermark (with time held and checks unspent) return all pages with `stale: true, partial: true` and a `continuation_token`; 10,001 candidate checks or 200 ms return ≤8 short lines with `continuation_token: null` and `earlier_changes: null`.
  - On a continuation: if 1,001 new eligible commits arrive after page 1 without changing the lines at `cut`, `expected == actual` holds and the continuation serves a stale page instead of refusing with `incomplete`, unlike check/time caps.
- **What this challenges:** Amendment 16 draft 11 Text A says *"Use the same public outcome for all caps"* and *"For the same pending page, use one generic incomplete refusal for any projection cap that prevents safe delivery"*, yet T56 explicitly requires *"all pages and in both forms"* for the commit cap while I-118 retains *"up to eight compact lines... without a continuation"* for expiry. Draft 11 contradicts itself; P49 could not satisfy both literally.
- **What a reader can learn of hidden acts:**
  - Seeing the commit-cap shape proves **>1,000 eligible (visible) commits**, because hidden commits do not count toward `SCAN_COMMITS`. It does not reveal hidden acts.
  - Seeing the check/time-cap shape (≤8 lines, no continuation) when visible traffic is small suggests either host load or **hidden work** exhausting `SCAN_CHECKS` (10,000) or `SCAN_SECONDS` (200 ms). Amendment 16 already discloses that hidden work can cause generic incompleteness through those two caps.
- **Evidence:** Reasoned from code and text.
- **Smallest repair:** Route the first-page contradiction to D4/owner to state whether "same public outcome" covers only the marks (`stale: true, partial: true`, `as_of: null`, `consistency_token: null`) and refusal reason, or also the fallback shape. For continuations, if identical behavior across caps is wanted, raise `_incomplete()` at `overview.py:1045` whenever `stale` is true and `expected is not None`.

### F-GP49-03 · limit · Medium · `scan.judged_hidden` is reset on each reassembly build, dropping cutoffs from `overview_cutoffs`
- **Where:** `src/upms/overview.py:734` (`scan.judged_hidden = False`), interacting with `709-712` (`recheck`), `740-742` (`ended`), and `848-853` (`build`).
- **Concrete case:** Build 1 judges a hidden change (`scan.judged_hidden = True`) and succeeds. At release (or after a barrier triggers `build()` to re-run `recheck`), `recheck` runs `state(scan).changes(...)` and hits `ScanExpired` (or finds a visible change), raising `Reassemble`. Build 2 enters `build_page`, resets `scan.judged_hidden = False` at line 734, immediately hits `scan.check()` (`ScanExpired`) at line 745 before judging anything, and `ended("time")` skips `delivery.count_cutoff("time")`.
- **Evidence:** Reasoned from code.
- **Smallest repair:** Keep `scan.judged_hidden` for the lifetime of the `Scan` object (initialized to `False` in `Scan.__init__`) and remove the reset at `src/upms/overview.py:734`.

### F-GP49-04 · limit · Low · `Projection.changes` skips `restriction_tag_added` and `deletion_barrier` outbox rows
- **Where:** `src/upms/overview.py:404-420`, interacting with `src/upms/scope_controls.py:116` and `src/upms/deletion.py:644`.
- **Concrete case:** `restriction_tag_added` writes `o.refs = [target]` and `deletion_barrier` writes `o.refs = [deletion_id, *refs]`. Neither writes a new `canonical.record` or `canonical.control` at `o.commit_position`, so `(rev, commit) in written` is always false and `Projection.changes()` skips both.
- **Impact:** Release safety is **not** affected, because `untouched()` (`src/upms/overview.py:575`) checks `o.refs ?| used` directly and catches tags/deletions on any record in `view.used`. However, `cut()` does not count them toward `SCAN_COMMITS` (and `WholeGap`'s independent `gap()` SQL skips them for the same reason), and `overlay()` emits no `Change` line for them (same as base F77).
- **Evidence:** Reasoned from code.
- **Smallest repair:** Either document in I-118 / Text A that outbox-only tag/barrier rows are excluded from `changes()` (since `untouched()` and canonical reads enforce them), or resolve them in `changes()` under the same `usable` and check budget.

### F-GP49-05 · limit · Low · `search` and `get_history` still emit `v1.` tokens whose byte length varies with `position`
- **Where:** `src/upms/search.py:2978`, `src/upms/history.py:114` (neither passes `compact=True`).
- **Concrete case:** In the offline probe, `v2.` tokens (`overview.py:662`) were strictly **138 bytes** at both `position=10` and `10**12`, whereas `v1.` tokens grew with the digits of `position` (**282 bytes** at `1`, **285** at `999`, **286** at `1000`, **298** at `10**12`).
- **Scope:** Amendment 16 Text A amends §11.3 (overviews/contexts), where `overview.py` uses `compact=True`. Not a `must` for P49.
- **Evidence:** Reproduced offline.
- **Smallest repair:** Note §11.3's scope, or adopt `compact=True` in `search.py` and `history.py` where scope IDs qualify.

### F-GP49-06 · limit · Low · A stale continuation masks a real projection change as `incomplete`
- **Where:** `src/upms/overview.py:1043-1049`.
- **Concrete case:** A continuation whose visible lines actually changed while the hub is >1,000 eligible commits behind receives `position_unsatisfied{reason: incomplete}` (which tells the caller to retry unchanged) instead of `hub_projection_changed` / `context_projection_changed`. The author notes this as weak point 3; it resolves once catch-up finishes.
- **Evidence:** Reasoned from code.
- **Smallest repair:** Leave as-is (avoiding a hidden-vs-visible signal while stale) and ensure caller guidance reflects that repeated `incomplete` resolves after catch-up.

### F-GP49-07 · wish · Low · Coverage and minor recovery gaps
- `tests/test_hidden_changes.py`: `test_W75_a_changed_position_moves_no_token_size` checks byte length (`len`) only, not `sizer.count` distribution across positions.
- `test_W75_the_checks_of_a_build_end_at_10000` covers >1,000 physical commits, not the narrow physical gap (<1,000 physical commits, 10,001 checks) named in W-75.
- `test_W75_the_owner_alone_sees_how_many_builds_a_cap_ended_after_hidden_work` does not cover a retry or a cutoff during `recheck` (which would catch `F-GP49-03`).
- `test_W76_a_deleted_act_withholds_and_a_deleted_hidden_one_does_not` inserts a synthetic tombstone row directly instead of running a real purge (already noted in the report).
- No test exercises a `source_offset` page hitting `NothingFits` (which would catch `F-GP49-01`).
- `test_W77_the_displaced_row_is_checked_at_release_and_at_the_send` tests `expand`, not `get_overview` or `get_context` (including `begin` appended to `alone.items`).
- `src/upms/history.py:141-143` compares `need`/`row` against `remaining` before subtracting `alone.measured_ref`, so near the boundary `retry["detail"]` can stay `"full"` until `delivery.read` evaluates `failure.recovery(left, class_limit)`.

---

## Answers to the brief's six questions

1. **Texts A to D of Amendment 16 — built? anything unasked?**
   - **Text A:** Eligible-change decision (`Projection.usable`, `own_grant`, `Projection.changes`), 1,000 eligible commits / 10,000 checks charged before running / 200 ms starting at first build / cursor batches of 256, earlier count last (`null` and stale/partial if cut), release recheck ignoring unrelated hidden/control/grant changes, `position_unsatisfied{reason: incomplete}` for capped continuations, and `overview_cutoffs` in owner-only `status` are all built. Gaps: `F-GP49-02` (first-page and continuation shape difference), `F-GP49-03` (`judged_hidden` reset), and `F-GP49-04` (`restriction_tag_added`/`deletion_barrier` skipped by `changes()`).
   - **Text B:** `coordination.closed_for` and `ACT` implement scope/right/tag exclusion (open, including after purge) vs readable suppressed/deleted act (withheld) across overview, context and hits, `expand`, `search`, key offer and offer admission, and `label_index._KEYS`. `coordination._revision_conflict` already implements generic `revision_conflict` without `current_revision` when the act is unreadable and names it when readable (including on retry).
   - **Text C:** Two-sentence `NOTICE` on every overview/context page (including empty), second sentence `STATUS_NOTICE` on `expand`, `search`, key-offer, and `get_history` pages with coordination content, `notice_page` charged via normal release path with `left = remaining - content.measured_ref` for recovery, `memory_ref=0` for `search` at `max_content=0` with structure/task room, and displaced-row recheck are all built. Gap: `F-GP49-01` (`overview.py:1085`, source-walk `NothingFits`).
   - **Text D:** Matches the zero-allowance and structure-part behavior implemented across `delivery.py`, `overview.py`, `coordination.py`, `history.py`, and `search.py`.
   - **Unasked additions:** The shorter `starting_checkpoint` form (`F-RP44R-02`) and the `get_context` packer `fixed` measurement fix (`overview.py:1224`), both sensible and scoped.

2. **Author's three questions:**
   - **(a) Commit cap vs check/time caps distinguishable:** See `F-GP49-02`. Amendment 16 draft 11 contradicts itself between Text A ("same public outcome") and T56 ("all pages") vs I-118 (≤8 compact lines, no continuation). The commit-cap shape reveals >1,000 *eligible* commits, not hidden ones; the check/time-cap shape under low visible load can suggest hidden work (or host load), which Amendment 16 already discloses.
   - **(b) Random token sizes:** Reproduced offline. `overview.py:662` uses `compact=True` (`v2.`), which packs `position` as fixed 8-byte `>Q` and stays strictly **138 bytes** at `position=10` and `10**12`. `StandInTokens` counts varied **41–74** (mean **54.885** at `10`, **54.14** at `10**12`) purely from the random 96-bit AES-GCM nonce/ciphertext, so a hidden act shifting `position` cannot skew the distribution of `v2.` token sizes or page boundaries. Amendment 16 explicitly leaves random ciphertext variation open (R-36). Note `F-GP49-05` for `v1.` tokens in `search.py` and `history.py`.
   - **(c) Deletion previews have no notice:** Text C does **not** ask for one. `src/upms/deletion.py:290-292, 485` sends only `effect`, `revision_id`, and `kind_or_label` (the canonical record kind or `"input deleted"`), with no coordination value, status, conflict, or decision.

3. **Can a reader get a wrong statement as current?**
   - **Lines / statuses:** No case found where a hidden close/supersession removes a readable open record or leaks its status, receipt, or act ID. Purged hidden acts stay open (`closed_for` checks `tags_allow` in both `readable` and `deleted_link`); purged readable acts withhold the line.
   - **Counts / "complete" page:** A cut earlier count is `null` with `stale: true, partial: true, as_of: null, consistency_token: null`. `partial_page` marks `status="cut"` and includes `enumerated` and `omitted`.
   - **Continuations after a change:** `recheck` catches visible changes and controls/tags/deletions on `view.used` (including closing acts that were judged usable). On a stale hub, `F-GP49-06` masks a visible change as `incomplete` until catch-up finishes.

4. **Can the packer leave a row out without saying so, or exceed a page bound?**
   - No. `pack()` counts `returned`, `total`, and `remaining` (and `enumerated`/`omitted` in `partial_page`), issues a continuation when `end < total or hit_end < len(hits) or next_cursor is not None`, and re-measures every candidate page in full against `bound`. The `get_context` `fixed` fix (`overview.py:1224`) accurately avoids reserving `starting_checkpoint` when row 0 already carries `view.begin`. `notice_page` checks `size <= bound` and sets `measured_ref=size`, which `delivery.read` re-checks against `bound` (and `search.py` checks `accept(alone)` and `delivery.read` checks `content`/`structure`/`whole`).

5. **Merge into F98 (`overview.py`: `hit_expected` bool; capped view refuses with `incomplete`):**
   - `hit_expected` is `bool = False` in `Page` (`overview.py:254`) and assigned `"h" in extra` (`overview.py:678`), so `if hit_expected:` at lines 1045 and 1049 is right. (Line 1336 passes `hit_expected=None` only alongside `expected=None`.)
   - `if stale: raise _incomplete()` at line 1047 is right for preventing `hub_projection_changed`/`context_projection_changed` from distinguishing hidden vs visible cuts on a stale continuation, with the minor retry inconvenience noted in `F-GP49-06`.

6. **31 new `p49_` mutants:**
   - Verified offline: all **31** `p49_` mutant definitions exist and each anchor matches uniquely (0 bad anchors).
   - Sampled the critical ones by code inspection:
     - `p49_mixed_commit_whole`, `p49_no_cap_on_checks`, `p49_gap_fetched_whole`, `p49_checks_start_anew`, `p49_no_recheck_at_release`, `p49_any_commit_builds_again`, `p49_tag_on_an_act_not_seen`, `p49_cap_named`, `p49_commit_cap_says_changed`, `p49_cut_count_is_zero`, `p49_cut_count_on_a_current_page`, `p49_numbers_without_hidden_work`, `p49_numbers_of_the_owners_reads`, `p49_one_number_for_both_caps`, `p49_hidden_act_withholds`, `p49_suppressed_act_reopens`, `p49_deleted_act_reopens`, `p49_offer_from_the_stored_status`, `p49_search_shows_the_stored_status`, `p49_label_goes_with_a_hidden_act`, `p49_notice_on_every_search`, `p49_no_notice_with_a_hit`, `p49_notice_as_an_excerpt`, `p49_no_notice_page_in_search`, `p49_no_notice_page_in_a_view`, `p49_both_sentences_in_expand`, `p49_notice_in_the_index_of_a_history`, `p49_no_notice_page_in_an_offer`, `p49_recovery_ignores_the_notice`, `p49_displaced_row_unchecked`, `p49_fixed_part_names_a_shown_start` — each edits the exact guard its name describes and is targeted at an assertion that fails for that reason.
   - Note: `p49_displaced_row_unchecked` is genuinely caught by the `by_the_store` subcase (direct SQL tag, no barrier), whereas the `self.embargo` subcase would also be caught by the release barrier. `p49_deleted_act_reopens` is caught using a synthetic tombstone row rather than a real purge.

---

## Files read, what I ran, and what I did not examine

- **Read:** `scratch/P49.diff` (all 3,307 lines), `workplans/active/UPMS_Increment_16c_Boost_P49_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P44R_Claude_Review_2026-12-26.md`, `scratch/UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md`, `src/upms/overview.py`, `src/upms/coordination.py` (selected ranges covering `ACT`, `closed_for`, `_open_rows`, `offer_items`, `offer_result`, `projection_rows`, `_revision_conflict`, `_can_close`, `_target`, `_act`, `load_key`, `_new_key`, `_decision`, `_offer`, `_admit_offer`, `record`, `close`, `_vectors_incomplete`, `_released_unevaluated`), `src/upms/delivery.py` (lines 170-240, 340-480), `src/upms/history.py`, `src/upms/search.py` (selected ranges covering `_filters`, `_record_rows`, `_coordination_population`, `context_hits`, `_coordination_details`, `_ordering`, `_page_texts`, `_content`, `_rendering`), `src/upms/authz.py`, `src/upms/label_index.py` (lines 1-60), `src/upms/daemon.py` (lines 870-905, 1815-1840), `src/upms/tokens.py`, `src/upms/reads.py` (lines 1-100, 160-215, 490-560), `src/upms/deletion.py` (lines 240-315, 470-550, 625-655, 1290-1315), `src/upms/scope_controls.py` (lines 40-65, 95-124), `src/upms/logged.py` (lines 1115-1145, 1225-1255), `src/upms/lifecycle.py` (lines 90-130), `src/upms/purge.py` (lines 230-265), `src/upms/discover.py` (lines 105-140).
- **Ran:**
  - `ls` and targeted `grep` checks inside the workspace (all `outbox`, `coordination_action`, `NothingFits`, `expand`, `overview_incomplete`, `STATUS_NOTICE`, `notice_page`, `closed_for`, `kind_or_label`).
  - Short offline Python probe on `upms.tokens` + `upms.refsize` (measuring byte lengths and `StandInTokens` counts of `v2.` and `v1.` tokens across positions).
  - Short offline Python check verifying all 31 `p49_` mutant anchors exist uniquely in their target files.
- **Not examined / not run:** No database tests, test modules, or suites were run (`psycopg` is not installed in the sandbox `python3`, and the brief prohibits running suites). I did not run the mutants, did not measure reply timings or pilot-host load, did not inspect real purges or restarts, did not inspect the send boundary under memory pressure, and did not read `src/upms/README.md` or `tests/README.md` beyond the diff.

---

## Required closing answers

- **Material findings:** Seven findings reported above (`F-GP49-01` `must`, `F-GP49-02` `limit` + `SERIOUS CHALLENGE` to Amendment 16 draft 11, `F-GP49-03` to `F-GP49-06` `limit`, `F-GP49-07` `wish`). No subagents were launched.
- **Realized results / gate evidence:** No database tests or gate evidence were run or produced; I ran only two short offline Python probes (token length/count variation and `p49_` mutant anchor uniqueness). Null envelope: examined code, diff, report, Amendment 16 draft 11, and offline token/anchor properties; did not examine live DB behavior, purged hidden acts, real restarts, host timings, retrieval quality, owner data, or send-boundary memory pressure.
- **Variants evaluated:** None (single subject: P49 merged into F98, inspected against its diff from F77).
- **Accepted authority tensions search:** Searched `scratch/UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` and `workplans/active/UPMS_Increment_16c_Boost_P44R_Claude_Review_2026-12-26.md` for internal tensions; found the contradiction in Amendment 16 draft 11 between Text A ("Use the same public outcome for all caps") and T56 ("all pages") vs I-118 (≤8 compact lines, no continuation), raised as `F-GP49-02`. I could not reach other branches, Git history, or D1/D2/D3 source texts outside this disposable export, and searched no recorded tensions there.
