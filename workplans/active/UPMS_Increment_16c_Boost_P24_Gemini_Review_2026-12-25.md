<!-- Gemini Helium (high effort, Antigravity CLI) review of piece P24, run on an export with 27 merged pieces by Claude's brief, 25 December 2026, after OpenAI's filter stopped the Codex review of the same export. Recorded unchanged below. -->

# Review: deletion preview repairs (piece P24)

**Verdict: PASS**

Reviewer: Gemini Helium (cross-family review of Claude Opus 5.6's code). Measured against D4 0.85 (§§7.1–7.2, 12.1–12.7, 13.1–13.2, 16, §24 R-12), evidence 1.89 (T84, BULK-1, T168, X5, X11, T148/T167), Amendments 1–6 and 8, and D1 1.22 (F-46, with the D-209 reading of F-46.3).

No finding breaks a ratified sentence or puts the owner's data or privacy at risk. Two items are limits to state in the README, and three are wishes. All findings below are **reasoned only** (no tests or database probes were run, per the host-load constraint).

---

## Answers to the five review questions

### 1. Complete readable preview, no disclosure of hidden records, and the timing sign

- **Readable coverage and truncation:** In `src/upms/deletion.py:260-273`, only readable entries returned by `_readable` consume `rooms = max(0, graph.NODES - len(selected))`, and `_descendants` now receives the full purge set `gone = [u["ref"] for u in affected]` instead of `affected[:graph.NODES]`. Every readable derived rendering and every readable descendant (up to `graph.NODES`) is listed, or `ancestry_truncated` is set to `True` when the limit is reached.
- **No disclosure of hidden records in outputs:**
  - *Counts and flag:* `truncated = len(visible) >= graph.NODES` (`src/upms/deletion.py:273`). Every row in `visible` passed `authz.readable` (or `"r"` for selected targets), so hidden records never change the flag or the total.
  - *Order:* `units` orders by `r.revision_id`, `_descendants` orders by `(revision_id, role)`, and `_readable` preserves input order (`src/upms/deletion.py:139`). Hidden records leave no gaps and do not reorder readable rows.
  - *Texts and errors:* `NOTICE` ("records you cannot see may depend on this") is fixed and always present. Refusals stay `not_found_or_unauthorized` without distinguishing missing from unreadable. `bulk` checks only `selection`, readable `targets`, and readable survivors outside `leaving = set(gone)`.
  - *Prefilter soundness (`_readable`, `src/upms/deletion.py:104-139`):* It can only drop records, never admit them, because every surviving row still goes through `authz.readable(conn, caller, row[0])`. It drops a row only when:
    - the row itself (`p.ref = p.part`) is tombstoned and not in applied redaction `target_refs` (so redacted originals still pass to `authz.readable`, matching `inspection` route semantics; a tombstoned edit link has `p.ref != p.part`, so it is not falsely dropped unless also withheld by scope rights, containment, or tags), or
    - the row or one of its direct rendering inputs (`of_revision`, `edit_link_refs`) fails `containment`, `tags_allow`, or `"r"` in `record_rights` (using `writer=None`, which does not affect `"r"`).
    - `reads.read_snapshot` (`src/upms/reads.py:137-142`) uses `REPEATABLE READ`, and `preview` runs inside one canonical transaction, so caching `scopes[scope]` inside `_readable` is consistent for the whole snapshot.
    - If `canonical.control.target_refs` ever held a JSON `null` on a redaction row, `NOT IN` would evaluate to `UNKNOWN` and fall back safely to `authz.readable`.
- **Timing sign:** The report calls timing growth with hidden copies a "faint sign." That understates the extreme case (0.03–0.05 s at 1,000 copies vs 2.0–2.2 s at 100,000 copies, and worse if hidden renderings are 2+ hops deep or many decisions carry `basis_records`). Even so, it is a **limit to state in the README**, not a defect to repair in P24: D4 0.85 §7.2 explicitly makes no constant-time claim ("Timing is measured as a residual (T167), with no constant-time claim"), §12.6 (D-205 B8) already accepts a stronger functional signal (a hidden rendering of a target can refuse confirmation with `preview_changed`), and `units` must enumerate all renderings of a target to purge every copy of its bytes. See **F-GP24-01**.

### 2. "Names more than 100 units" vs "deletes a whole scope" (D4 §12.6)

Yes, the new reading matches D4 0.85 §12.6:
- *"when it **names** more than 100 units (**initial default**), or when it **deletes** a whole scope (§24 reading R-12)."*
- Counting only named targets (`targets = set(selected)`) for `> 100` matches the verb "names" and is the only reading consistent with D1 F-46.2: counting derived renderings toward 100 would let 100 hidden copies of one target flip a deletion from immediate to `scheduled`, revealing their existence.
- Excluding `leaving = set(gone)` (targets plus renderings purged with them) from the whole-scope survivor check matches "deletes a whole scope" and "is purged with it." If only an event and its rendering are readable in a scope, deleting the event deletes the whole readable scope and waits the hour.
- Keeping P14's clearer wording proposal with the owner remains harmless, but no text change is needed for this repair.

### 3. Simpler statement and `prepare=False`

- **Exact equivalence:**
  - In `_affected_segments` (`src/upms/deletion.py:574-594`), `UNION` deduplicates `(revision_id, tier)` pairs (treating two `NULL`s as equal), and `SELECT DISTINCT s.segment_id, s.scope_id` with `r.hit_tier IS NULL OR r.hit_tier = s.tier` is mathematically identical to the old `GROUP BY` + `bool_or` + `r.direct OR (s.tier = 'A' AND r.rendering) OR (s.tier = 'E2' AND r.declaration)`.
  - `_names(column)` (`src/upms/deletion.py:96-101`) is equivalent to `column ?| %(refs)s` for JSON arrays of string IDs. Both `canonical.release.released_revisions` and `canonical.rendering.edit_link_refs` are `jsonb NOT NULL DEFAULT '[]'` populated with revision ID strings. All three call sites pass string literals to `_names`.
- **Boundedness with 100 targets, long chains, and a lasting connection:**
  - `prepare=False` on `units` (`src/upms/deletion.py:156`), `_descendants` (`src/upms/deletion.py:212`), and `_affected_segments` (`src/upms/deletion.py:594`) prevents PostgreSQL from switching to a generic plan on the committer's lasting connection, so each call is planned for the actual target array size.
  - `_readable` works in batches of 100 with `OFFSET 0` primary-key lookups, so its queries stay small even if a generic plan is chosen.
  - **Caveats:**
    - `c.basis_records ?| %(refs)s` in `_descendants` (`src/upms/deletion.py:209`) was not changed, so it remains pairwise against the full `gone` set (see **F-GP24-02**).
    - `_readable` checks only 1 hop (`of_revision` and `edit_link_refs`). Long rendering chains (`R1 -> R2 -> secret`, up to `graph.HOPS = 3` in `src/upms/authz.py:234`) fall through to per-record `authz.readable` calls. (Because `rendering.Edit.authorize` requires `of_revision` to be an original event, chains can only arise through `edit_link_refs`.)

### 4. Pre-P24 previews and whether confirmation can delete anything unnamed or unannounced

No path can delete something the shown preview did not name or announce:
- `digest` hashes `[selected, affected, visible, bindings, bulk]` (`src/upms/deletion.py:291`).
- Both `Operation.prepare` and `Operation.apply_live` (including scheduled execution at `execute_at`) recompute `snapshot` and require `fresh["digest"] == bound["digest"]` and matching `bulk` (`src/upms/deletion.py:722-724`, `778-780`).
- A pre-P24 preview whose `visible` or `bulk` changes under P24 (hidden copies hiding a readable dependent, or a rendering being the only other readable record in the scope) returns `preview_changed` and deletes nothing. (Although `ancestry_truncated` is not hashed separately, both before and after P24 it is a pure function of `len(visible)`, and `visible` is hashed.)
- On a current confirmation, what is deleted is `affected` (`units`): every target (named in `visible`), every readable rendering (named in `visible` unless `ancestry_truncated` is `True`, which announces the cut), and any hidden rendering of a target (covered by the fixed `NOTICE` and explicitly permitted by D4 §12.6 / D-205 B8). Authored descendants are never deleted.

### 5. Tests and `p24_` mutants (by reading)

All nine `p24_` mutants (`tests/review_mutants.py:12702-12733`) target real defects and should fail at the intended assertions:
- `p24_hidden_copies_take_places`, `p24_first_units_searched`, `p24_flag_counts_hidden`, `p24_each_hidden_copy_checked`, and `p24_copies_counted_as_named` all hit `test_T84_hidden_copies_change_nothing_that_the_preview_shows`. Because `new_id()` uses lowercase base32 (`a-z2-7`), prefix `'000'` always sorts strictly before every generated target ID, so `1,000` `'000'` copies reliably push both targets past `gone[:1000]`.
- `p24_redacted_dropped` hits `test_T84_the_batched_check_agrees_with_the_right_to_each_record`.
- `p24_copy_remains` hits `test_BULK1_no_readable_survivor_after_the_exact_purge`.
- `p24_one_plan_for_every_size` and `p24_hit_in_every_tier` hit `test_T168_segment_lookup_reads_only_candidate_records`.

Minor coverage and isolation gaps are listed under **F-GP24-04**. Note also that in this merged export, `tests/test_deletion.py` and `tests/review_mutants.py` have different SHA-256 hashes from the P24 report (consistent with 27 merged pieces), while `src/upms/deletion.py` matches byte-for-byte.

---

## Findings

### F-GP24-01 · Medium · a limit to state in the README
- **Where:** `src/upms/deletion.py:123-139`, `src/upms/deletion.py:260-268`; report "Weak points and open matters".
- **What:** Calling timing growth with hidden copies a "faint sign" understates large stores. At 100,000 hidden copies, a preview takes ~2.0–2.2 s (vs ~0.03–0.05 s at 1,000), and confirmation re-runs `snapshot()` while holding the committer—blocking other commits and competing with the 2 s barrier acknowledgement target (§13.2). Hidden renderings that are only hidden 2+ hops deep (`R1 -> R2 -> secret`) bypass the 1-hop set prefilter and cost one `authz.readable` call each.
- **Concrete case:** A target with 100,000 hidden copies (or thousands of untagged renderings linking through a second rendering to a restricted record) causes measurable multi-second latency on `delete_preview` and `delete_confirm`.
- **Basis:** Reasoned from the code and the report's reported timings.
- **Smallest repair:** Do not cap `_readable` (which would re-introduce truncation leaks). State this plainly in the README as a known timing residual (§7.2, T167) and confirmation-latency limit alongside D-205 B8, including the 2-hop link fallback.

### F-GP24-02 · Low · a limit to state in the README
- **Where:** `src/upms/deletion.py:209`.
- **What:** `_descendants` still uses `c.basis_records ?| %(refs)s` with the full `gone` array.
- **Concrete case:** A target with 100,000 hidden copies in a store with many decisions carrying `basis_records` makes `_descendants` compare every decision's basis element against every element of `gone` (pairwise work).
- **Basis:** Reasoned from the SQL.
- **Smallest repair:** Document in the README as part of the large-purge-set limit; in a later change, guard the type and reuse `_names`: `jsonb_typeof(c.basis_records) = 'array' AND EXISTS (SELECT 1 FROM jsonb_array_elements_text(c.basis_records) x(ref) WHERE x.ref = ANY(%(refs)s))`, keeping `prepare=False`.

### F-GP24-03 · Low · a wish
- **Where:** `src/upms/deletion.py:266-273`.
- **What:** `truncated = len(visible) >= graph.NODES` reports truncation on an exact fit when nothing was omitted.
- **Concrete case:** With `graph.NODES = 5`, 2 targets + 1 readable copy + 2 readable notes fill all 5 slots with 0 omitted entries, yet `ancestry_coverage` says `"truncated. Unreached derivatives are treated as affected."` (This reveals nothing hidden, because only readable entries count.)
- **Basis:** Reasoned from the code (also noted in the report).
- **Smallest repair:** When `rooms > 0`, fetch up to `rooms + 1` readable entries across `derived` and `effects`, display at most `rooms`, and set `truncated` only when a `(rooms + 1)`th readable entry exists (or `len(selected) > graph.NODES`).

### F-GP24-04 · Low · a wish
- **Where:** `tests/test_deletion.py:459-578`, `tests/review_mutants.py:5298-5301`, `tests/review_mutants.py:12725-12729`.
- **What:** Four small test/mutant gaps:
  1. `test_T84_the_batched_check_agrees_with_the_right_to_each_record` tests only the owner in one scope (direct, known session, unknown session). It does not cover contained scopes, a second principal or tenant, a second scope with different rights/grants, a rendering whose `of_revision` is redacted, or a 2-hop hidden link.
  2. `test_T84_hidden_copies_change_nothing_that_the_preview_shows` checks `places in (1000, 6, 4, 2)` (never exact fit `5`) and calls `deletion.snapshot` directly rather than through `delete_preview` / `delete_confirm`.
  3. `p24_one_plan_for_every_size` drops `prepare=False` only from `_affected_segments` (not `_descendants` or `units`, though the test checks all three are absent from `pg_prepared_statements`). Checking `pg_prepared_statements` with one target proves the statements are unnamed, not that PostgreSQL avoids pairwise plans at 100 or 10,000 targets.
  4. The re-anchored `c16c5_hidden_dependent_refuses` removes `_readable` from `effects`, so the release gate refuses to send the preview before the confirmation-digest assertion runs. It still catches leakage of a hidden dependent, just at an earlier check.
- **Basis:** Reasoned from reading the tests and mutants.
- **Smallest repair:** Extend `test_T84_the_batched_check_agrees_with_the_right_to_each_record` with a contained scope, second principal/scope, and 2-hop hidden link; add two small mutants removing `prepare=False` from `_descendants` and `units`; note or re-aim `c16c5_hidden_dependent_refuses` if you want it to isolate the digest check.

### F-GP24-05 · Low · a wish (code that can go)
- **Where:** `src/upms/deletion.py:62`, `src/upms/deletion.py:104-140`, `src/upms/deletion.py:136`, `src/upms/deletion.py:203`.
- **What:** Small leftovers that can be trimmed later:
  - `_readable` (`src/upms/deletion.py:136`) and `_descendants` (`src/upms/deletion.py:203`) use `SELECT *` from `canonical.record` when only a few columns are needed (`home_scope`, `owner`, `restriction_tags`, `revision_id`, `logical_id` in `_readable`).
  - `_readable` re-queries `scope_rights`, `session_grant`, and `containment` once for the home `scope` that `snapshot` already loaded (`src/upms/deletion.py:222, 232-233`).
  - Extending `authz.readable_revisions` to support the `"inspection"` route would allow `_readable` in `deletion.py` to go entirely (outside P24's scope).
  - `is_bulk`'s third parameter `population` (`src/upms/deletion.py:62`) is only passed by `test_BULK1_classification_boundaries`; `snapshot` always passes `None`.
- **Basis:** Reasoned from the code.
- **Smallest repair:** Trim `SELECT *` and pass pre-fetched `scopes` only when next touching `deletion.py`; leave `authz.readable_revisions` unification and `is_bulk` cleanup for a separate small change.

---

## Files read, what ran, and what was not examined

- **Files read:** `P24.diff`, `workplans/active/UPMS_Increment_16c_Boost_P24_Report_2026-12-25.md`, `workplans/active/UPMS_Increment_16c_Boost_P14_Claude_Review_2026-12-25.md`, `src/upms/deletion.py` (full), `src/upms/authz.py` (full), `src/upms/graph.py` (full), `src/upms/ids.py` (full), `src/upms/rendering.py` (lines 1–118), `src/upms/lifecycle.py` (lines 1–120), `src/upms/release.py` (lines 1–120), `src/upms/committer.py` (lines 565–600), `tests/test_deletion.py` (lines 60–95, 238–256, 335–372, 405–585), relevant excerpts of `src/upms/index.py`, `src/upms/reads.py`, `src/upms/coordination.py`, `src/upms/delivery.py`, `src/upms/daemon.py`, `src/upms/db/migrations/`, `tests/review_mutants.py` (`p24_` and re-anchored entries), D4 0.85 (§§7.1–7.3, 12.1–12.7, 13.1–13.3, 16, §24 R-12), evidence 1.89 (T84, BULK-1, T168, X5, X11, T148/T167, T63, T02, T111, BK-5), D1 1.22 (F-46), the D-209 reading of F-46.3, and the owner ratification records for D-209 and Amendments 1–6 and 8 (D-210, D-211, D-212, D-214, D-215, D-216, D-219).
- **Commands run:** Directory listings, targeted `grep` searches, `sha256sum` on `src/upms/deletion.py` (`d61659165eadf44defef5ab8655e05a46bf0ef9f45fe8b2410f3c18042c28131`, matches report), `tests/test_deletion.py` (`fd911d5a7ed2e69b55967e345a2f0fffa457b3bdbdbbe41ca3ea886a7fb7ec4a`, merged copy), and `tests/review_mutants.py` (`8ef48019569ed5934df764c90ca7aa23ecc7b07fcb0860d02b018992385f3fa8`, merged copy). No test modules, suites, database queries, or probes were run.
- **Not examined:** Live execution of tests, mutants, or PostgreSQL query plans; `test_bulk_delay_db`, Unix-socket mirror tests, and the pre-existing failures mentioned in the report; `authz.readable_revisions` equivalence beyond reading; D2 1.18; Core 6.34 directly (not located under `workplans/active/UPMS_Architecture_Core_6_34*`); real data, concurrency, restore replay, and full-hour T168 runs.

---

## Required closing answers

- **Material findings (including from tools or agents launched):** F-GP24-01 through F-GP24-05 above (0 must be repaired before use, 2 limits to state in the README, 3 wishes). No agents were launched.
- **Realized results / gate evidence and null envelope:** I did not produce or run realized results, and did not prepare gate evidence; I reviewed the report's claims against the source code and ratified texts by reading. Examined: `P24.diff`, `src/upms/deletion.py`, the P24 tests and `p24_` mutants, supporting authorization/release/lifecycle/committer/snapshot code, and the ratified text clauses listed above. Material areas not examined: live execution of tests or mutants, database query plans under real or synthetic load (including 100-target and 100,000-copy timing), concurrency/committer blocking, contained scopes and multi-principal cases in `_readable`, Core 6.34 directly, D2 1.18, and restore/replica behavior.
- **Multiple variants evaluated:** None; I reviewed only the single merged implementation in this export.
- **Recorded tensions against accepted authority:** I searched `workplans/active/UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md`, the ratification records for Amendments 1–6 and 8 (D-210 to D-212, D-214 to D-216, D-219), `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md`, D1 1.22 F-46, and grepped `UPMS_Owner_Ratification_D205_Package_2026-12-03.md` and `UPMS_Owner_Ratification_D207_Package_2026-12-03.md`. I could not locate Core 6.34 under `workplans/active/UPMS_Architecture_Core_6_34*` and did not search decision records outside those files or Git history (disposable export has no Git history). I found no recorded conflict on hidden records in deletion previews or on the whole-scope/named-units reading of §12.6.
