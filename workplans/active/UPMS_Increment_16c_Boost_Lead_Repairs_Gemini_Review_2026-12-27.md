# Review B80: the lead's repairs after two reviews

Governing protocol: SSDP 7.2.1. Outside reviewer: Gemini Helium (High). Basis: `scratch/b79-repairs.diff` and `scratch/rp100-repairs.diff` against D4 0.86 and evidence 1.90 (D-242) with Amendments 1 (draft 6), 2 (draft 5), 3 (draft 5), 4 (draft 3) and 6 (draft 4) (D-244 to D-248), core 6.35, annex 6.33, pilot profile 0.61, D1 1.22 and D2 1.18.

**Verdict: NO-PASS.** Six `must` findings (F-GB80-01 to F-GB80-06) and three `limit` findings (F-GB80-07 to F-GB80-09). No new `SERIOUS CHALLENGE` to ratified text (F-B79-01 remains open separately).

| # | Question | Result | Summary |
| --- | --- | --- | --- |
| 1 | `lifecycle.Correction.prepare` | **does not hold** | Multi-key forms, empty forms and non-`True` retractions are now refused without logging a conflict or reading old text, but `replacement=None` or a non-string on a `coordination` record still writes a `superseded` conflict for another caller (F-GB80-05). `language_tag` is also allowed on `task_checkpoint` events (F-GB80-04). |
| 2 | `tests/test_t145_db.py`, `open_borders` | **does not hold** | Not independent of the product (reads `self.now["E1"]`), ignores published runs and border signs, omits the published half of split runs, mis-evaluates renderings copying an atom from a source in `beside`, matches a lone empty span against itself, ignores span contiguity and redaction gaps, and treats non-border E2 kinds as open (F-GB80-06). |
| 3 | `terminal` | **holds with limits** | Lone CR becomes LF and CR LF stays, including across read boundaries and when ending a paste; no other byte is changed or lost. However, CR→LF is unconditional even when `ICRNL` is off (or `IGNCR`/`INLCR` is on), and a chunk-trailing CR is held for one read (F-GB80-08). |
| 4 | `deletion` | **does not hold** | Preview, confirmation, receipt and status no longer emit checkpoint `spans`, and `status_page` does not leak to non-owners or duplicate records. However: (a) cross-scope newly-tagged records crash `deletion_status` with `release_unavailable` (F-GB80-01); (b) newly-tagged records trigger 2×N SQL queries run twice per reply (F-GB80-02); (c) `deletion.scheduled()` (`upms status`) omits records tagged after confirmation (F-GB80-03); (d) `correct(language_tag=...)` leaks a checkpoint's stored span count (F-GB80-04); (e) `write`-right checking differs before vs after confirmation (F-GB80-07). |
| 5 | Tests and faults | **holds with limits** | All 10 relevant mutant anchors match once, `test_p65.py` now uses an independent literal matching Amendment 4 draft 3, and `test_hidden_changes.py` matches `release._commit`. Retirement of `c10b_r1_incoming_label_ignores_tags` holds only via `daemon._coordinate` (direct owner calls to `coordination.record` still reach line 584). Test gaps remain for F-GB80-01 to -03, -05, and end-to-end `release._commit` inspection batching (F-GB80-09). |

---

## Matrix for Question 1 (`lifecycle.Correction.prepare`)

Reproduced directly on `lifecycle.Barrier.prepare` with a stubbed DB connection (`[OLD]` = calls `reads.target`, reads `canonical.coordination.sealed`, or reads `canonical.rendering`). Sending the **same `request_id` twice** replays the stored idempotency row (`logged.py:269`) for both `CONFLICT` (`_commit_unlogged`) and terminal `ERR(capture_rejected)` (`_refuse_unlogged`), writing at most one act. Sending **two distinct `request_id`s** writes one conflict act per `CONFLICT` call.

- **`coordination` (open):**
  - `{}`, `retr=False`, `retr=None`, `retr=1`: both → `ERR(capture_rejected:correction_mode)`
  - `tag=ok`, `tag=None`, `repl+tag`, `retr=True+tag`, `retr=False+tag`, all 3: both → `ERR(capture_rejected:language_tag)`
  - `repl+retr=False`, `repl+retr=True`, `repl+retr=None`: both → `ERR(capture_rejected:correction_mode)`
  - `repl='hi'`, `repl=''`: author → `PREPARED(replacement)[OLD]`; other → `CONFLICT`
  - `repl=None`, `repl=123`: author → `ERR(capture_rejected:replacement)`; **other → `CONFLICT`** (F-GB80-05)
  - `retr=True`: author → `PREPARED(retraction)`; other → `CONFLICT`
- **`coordination` (superseded):**
  - Same as open except `repl='hi'`, `repl=''`, `repl=None`, `repl=123`: author → `ERR(revision_conflict)`; other → `CONFLICT` (F-GB80-05). `retr=True`: author → `PREPARED(retraction)`; other → `CONFLICT`.
- **`event` (`channel=direct`):**
  - `{}`, `retr=False/None/1`, `repl+retr=*`: both → `ERR(capture_rejected:correction_mode)`
  - `tag=None`, `*+tag`: both → `ERR(capture_rejected:language_tag)`
  - `tag=ok`: both → `PREPARED(language_tag)`
  - `repl='hi'`, `repl=''`: both → `PREPARED(replacement)[OLD]`
  - `repl=None`, `repl=123`: both → `ERR(capture_rejected:replacement)[OLD]` (reads target before type check)
  - `retr=True`: both → `PREPARED(retraction)`
- **`event` (`channel=task_checkpoint`):**
  - `repl='hi'/'':/None/123`: both → `ERR(capture_rejected:checkpoint_fields)[OLD]`
  - `retr=True`: both → `PREPARED(retraction)`
  - **`tag=ok`: both → `PREPARED(language_tag)`** (leaks stored span count — F-GB80-04)
  - All other shapes: refused as for `event`.
- **`rendering`:**
  - `repl=*`: both → `ERR(capture_rejected:rendering_edit)`
  - `retr=True`: both → `PREPARED(retraction)`
  - `tag=ok`, `tag=None`, `*+tag`: both → `ERR(capture_rejected:language_tag)`
  - All other shapes: refused (`correction_mode`).
- **`key_registry_entry`:**
  - `repl=*`: both → `ERR(capture_rejected:replacement)`
  - `retr=True`: both → `ERR(capture_rejected:correction_target)`
  - `tag=ok`, `tag=None`, `*+tag`: both → `ERR(capture_rejected:language_tag)`
  - All other shapes: refused (`correction_mode`).

---

## Findings

### F-GB80-01 · must · High · Cross-scope newly-tagged record crashes `deletion_status`
- **Sentence and location:** `src/upms/deletion.py:1626,1660-1667,1715` and `src/upms/release.py:527-530` — "`scopes = sorted({scope, *(home for _, home, _ in row["selection"].get("shown_restricted", ()))})`" vs "`if not item_scopes <= set(scopes): raise UpmsError("release_unavailable")`".
- **Concrete case:** Pilot owner has `scope1` and `scope2`. Target `T` lives in `scope1`; rendering or descendant `D` lives in `scope2`. Nothing is tagged at confirmation, so `shown_restricted` is empty and `scopes` in `status_page` is `[scope1]`. Owner then tags `D`. Calling `upms_deletion_status` adds `D` to `restricted` and `Content.items`; `release.commit` sees `item_scopes = {scope2}` not in `{scope1}` and raises `release_unavailable`.
- **Verification:** Reasoned from code (no database available in this environment).
- **Smallest repair:** Collect the `scopes` of newly-tagged `restricted` entries before acquiring the release right (or pass a `rebuild` callback to `delivery.read` when `item_scopes` grows).

### F-GB80-02 · must · High · 2×N per-record SQL queries (4×N per reply) in `deletion_status`
- **Sentence and location:** `src/upms/deletion.py:1666` (inside `projection(conn)`, invoked at `1675` and `1711`) — "`restricted += [[ref, home, _restricted_kind(conn, tenant, ref, authz._target(conn, ref)[6])] for ref, home in dict(rows).items() if ref in named]`".
- **Concrete case:** For a 100,000-record scope deletion where the owner tags those records after confirmation, `projection(conn)` executes `authz._target(conn, ref)` (4-table join plus tombstone `EXISTS`) and `_restricted_kind` (event lookup) once per record in `named` — up to 200,000 queries in `build()` and another 200,000 in `validate(txn)` at release (holding the release validation path). (When no record is tagged after confirmation, `named` is empty and the loop does not query, though `descendants = list(...)` still materializes all rows.)
- **Verification:** Reasoned from code.
- **Smallest repair:** Replace the per-record calls with one batched `SELECT r.revision_id, r.kind, e.channel ... WHERE r.revision_id = ANY(%s)` query for `named` (reusing `u["kind"]` for `units`).

### F-GB80-03 · must · Medium · `deletion.scheduled()` (`upms status`) omits records tagged after confirmation
- **Sentence and location:** `src/upms/deletion.py:1725-1742` (called by `src/upms/daemon.py:1126`) — "`if restricted := row["selection"].get("shown_restricted"):`".
- **Concrete case:** Owner confirms a 1-hour scheduled bulk deletion of `T`, then tags `T` (or a dependent `D`) during the delay. Under D4 §12.6 ("Own tagged records", Amendment 4 draft 3), every step — "including scheduled-deletion listings, from first use" — must name every record that only tags withhold. `upms_deletion_status` now names it, while `upms status` (`scheduled_deletions`) still reports only `shown_restricted` from confirmation time.
- **Verification:** Reasoned from code.
- **Smallest repair:** Extract the owner re-query from `status_page` (batched, per F-GB80-02) and call it in `deletion.scheduled()` too.

### F-GB80-04 · must · Medium · `correct(language_tag=...)` leaks checkpoint stored span count
- **Sentence and location:** `src/upms/lifecycle.py:210-220` and `726-730` — "`if "language_tag" in state: ... generation = _generation(conn, self.tenant, target, requested["span"])`".
- **Concrete case:** Deletion preview, confirmation, receipt and status no longer emit checkpoint `spans` (only `deletion.py:619` and `1670` call `_spans`, which now excludes `task_checkpoint`; `discover.py:344-349,376-378,439-440` withholds checkpoint geometry). Outside deletion, sending `correct(target_revision=checkpoint, language_tag={"span": k, "tag": "fr"})` succeeds with `PREPARED(language_tag)` for valid stored span indices and returns `capture_rejected{reason: "language_span"}` past the end. Since a checkpoint's stored span count depends on hidden citations, probing `k` reveals them (D4 §11.2, D1 F-46.2). (In `search.py`, no `task_checkpoint` filter exists either; `confidence_range` is the already-known F-RP100-04.)
- **Verification:** Reproduced on `lifecycle.Barrier.prepare` (`channel=task_checkpoint`, `tag=ok` → `PREPARED(language_tag)`). Reasoned for `search.py`.
- **Smallest repair:** Check `channel == "task_checkpoint"` in the `language_tag` branch of `lifecycle.Barrier.prepare` and refuse it (as `redaction` does at `lifecycle.py:237` and `rendering.py:45` does).

### F-GB80-05 · must · Medium · Invalid `replacement` value on `coordination` still records a conflict for another caller
- **Sentence and location:** `src/upms/lifecycle.py:202-205` — "`if kind == "coordination" and (given == {"replacement"} or given == {"retraction"} and state["retraction"] is True):`".
- **Concrete case:** Sending `correct(target_revision=foreign_coord, replacement=None)` or `replacement=123` checks key presence (`state.keys()`), not the shape/type of `replacement`. Another caller gets a committed `Unlogged` `superseded` conflict act on both open and superseded records, whereas the author gets `capture_rejected{reason: "replacement"}` (open) or `revision_conflict` (superseded). (Separately, on `event`, `repl=None`/`123` calls `reads.target` at `lifecycle.py:304` before checking `isinstance(value, str)` at `323`.)
- **Verification:** Reproduced on `lifecycle.Barrier.prepare`.
- **Smallest repair:** Validate the basic type of `state["replacement"]` (`isinstance(..., str)` for coordination/event; `dict` for rendering/checkpoint) before the conflict check and before `reads.target`, keeping the right check ahead of reading old text or screening content.

### F-GB80-06 · must · Medium · `open_borders` in `tests/test_t145_db.py` is not independent and lets wrong programs pass
- **Sentence and location:** `tests/test_t145_db.py:579-598` — "`published = set().union(*self.now["E1"].values())`" / "`beside = {ref: span for ref, span in spans.items() if ref not in published and ((ref[0], span.end) in begins or (ref[0], span.start) in ends)}`" / "`found = {atom: self.reference(beside.values(), group, atom)[0].keys() ...}`".
- **Concrete case (and wrong programs it lets pass):**
  1. **Product dependence & split runs:** Takes `published` from `self.now["E1"]` (`canonical.segment`), never checking border signs on published runs. For `(r1, 0)` published and `(r1, 1)` waiting, it returns only `{(r1, 1)}` — contradicting D4 §9.1 (D-248), which leaves both incident spans open. A wrong product that skips border checks on a published run (missing/corrupt entry, wrong generation, split across two E1 segments) or leaves the published neighbor decided passes.
  2. **Renderings with `raw_truth=False`:** Calls `self.reference(beside.values(), group, atom)` without `raw_truth=True`. When a rendering `r` copies `alpha` from a source `s` also in `beside`, `index_reference.match` drops `r`, so `open_borders` computes `Not(Term("alpha"))` as `None` (open) instead of `False` (decided) — letting a wrong product leave `r` undecided.
  3. **Empty spans and gaps:** A lone empty span `(r1, 0)` with `start == end` matches itself in `begins` and `ends` and is marked open. Byte equality ignores `span_no` contiguity and `redaction_offsets`/gaps.
  4. **E2 structural atoms:** Marks every `Structural` atom open on waiting multi-span E1 records, including `declared`, `referent`, `tag`, `key` and empty spellings that `e2.py:374` does not border-check.
  5. **Reason/notice gap:** `test_t145_db.py:548-550` checks only the keys of `result.unevaluated_spans` and `out.skipped`, not each span's reason string or `borders.NOTICE`.
- **Verification:** Reproduced items 1 (split run), 2 (rendering with `raw_truth=False`), 3 (lone empty span), and 4 (E2 `Structural` on waiting E1) with a standalone probe of the `open_borders` logic; reasoned item 5 from code.
- **Smallest repair:** Derive waiting/unverified runs independently from the fixture ledger (`self.waiting`, contiguous `span_no`, non-empty spans, redaction gaps, and independent segment/border-entry verification), mark *both* incident spans of any open border, pass `raw_truth=True` for atom presence in `open_borders`, exclude non-border E2 kinds (`declared`, `referent`, `tag`, `key`), and assert per-span `borders.REASON` values and `borders.NOTICE`.

### F-GB80-07 · limit · Low · Inconsistent `write` check on `deletion_status` for before- vs after-confirmation tags
- **Sentence and location:** `src/upms/deletion.py:731-749,1648,1660-1667` — `_require_restricted_owner` requires `authz.require_scope(conn, caller, scope, "w")` when `shown_restricted` is non-empty, whereas the new `pilot_owner` branch in `status_page` checks only `_admit(..., own_deletion=False)` (`read`).
- **Concrete case:** Owner has `read` without `write` on `scope1`. If a target was tagged before confirmation, `deletion_status` refuses with `forbidden`; if tagged after confirmation, `deletion_status` lists it under `restricted_records`.
- **Verification:** Reasoned from code.
- **Smallest repair:** Apply the same scope entitlement rule to both paths (either require `write` in the new branch or relax `_require_restricted_owner` for read-only status checks).

### F-GB80-08 · limit · Low · Terminal CR→LF rewrite ignores `ICRNL`/`IGNCR`/`INLCR` and holds trailing CR one read
- **Sentence and location:** `src/upms/terminal.py:330-333` — "`if field.endswith(b"\r") and number + 1 == len(fields): field, held = field[:-1], b"\r" + held`" and "`self.add(re.sub(rb"\r(?!\n)", b"\n", field))`".
- **Concrete case:** Unlike typed Enter (`terminal.py:290`, which checks `self.saved[0] & termios.ICRNL`), paste rewriting converts lone `\r` to `\n` unconditionally even with `ICRNL` off, `IGNCR` on, or `INLCR` on. Also, when a chunk ends with `\r` (alone or before a split escape prefix such as `\x1b[20`), that `\r` is held until the next `os.read`, delaying echo and size refusal (`ab\r` with `limit=2` refuses only when `c` arrives). All other cases tested (CR CR split, CR CRLF split, paste ending in CR same/split read, CR + split end mark, binary/control bytes `\x03\x1a\x1c\t\n\x01\x7f`) preserved bytes as intended.
- **Verification:** Reproduced via PTY probe with monkeypatched `os.read` and `select.select`.
- **Smallest repair:** Gate the rewrite on `self.saved[0] & termios.ICRNL` (or explicitly document the canonical-`ICRNL` assumption in the comment). Note that the one-read hold on a chunk-trailing `\r` is inherent to preserving split `\r\n`.

### F-GB80-09 · limit · Low · Retirement of `c10b_r1_incoming_label_ignores_tags` depends on `daemon.py`; minor test-coverage gaps
- **Sentence and location:** `tests/review_mutants.py:3745-3750` (removed entry), `src/upms/daemon.py:1802-1804`, `src/upms/coordination.py:584,854`, `tests/test_increment16c6b_db.py:668-670`.
- **Concrete case:** Through `daemon._coordinate`, non-empty `restriction_tags` are refused before `_prepare_offer` for both owner (`daemon.py:1802`, `question_confirmation_required`) and agent (`coordination.py:854`, `restriction_tags`), so `test_T55_C04_protected_first_offer_never_calls_model` cannot reach `coordination.py:584`. However, `coordination.record` itself only checks `caller.session_id is not None`, so direct owner calls (or a future confirmed direct-entry tag path under Amendment 2 item 1c) still rely on line 584. Separately, `test_increment16c6b_db.py:668-670` checks `authz.readable_revisions` directly instead of `release._commit` end-to-end as F-B79-11 requested; `test_lifecycle.py:446-459` omits `repl=None`/`123`, `retr+tag`, all-three, non-`True` retraction, author vs other, and other record kinds; `test_p96.py:227-260` covers only one scope and only `deletion_status`.
- **Verification:** Reasoned from code; verified all 10 remaining mutant anchors match once via AST/text check.
- **Smallest repair:** Add a direct unit test on `_prepare_offer` for a tagged owner request to keep `c10b_r1_incoming_label_ignores_tags` active (or document that its retirement relies on `daemon.py:1802`), and add an end-to-end `release._commit` inspection batching assertion.

---

## Scope, Files Read, Commands Run, and Limits

- **Files read:** `scratch/b79-repairs.diff`, `scratch/rp100-repairs.diff`, `workplans/active/UPMS_Increment_16c_Boost_Lead_Edits_Study_Sol_Review_2026-12-27.md`, `workplans/active/UPMS_Increment_16c_Boost_P99_P100_Claude_Review_2026-12-27.md`, `src/upms/lifecycle.py`, `src/upms/terminal.py`, `src/upms/deletion.py`, `src/upms/authz.py`, `src/upms/coordination.py`, `src/upms/borders.py`, `src/upms/index.py`, `src/upms/index_reference.py`, `src/upms/e2.py`, `src/upms/discover.py`, `src/upms/release.py`, `src/upms/delivery.py`, `src/upms/daemon.py`, `src/upms/logged.py`, `src/upms/search.py` (excerpts), `tests/test_t145_db.py`, `tests/test_increment10b_db.py` (excerpt), `tests/test_p65.py` (excerpt), `tests/test_p96.py` (excerpt), `tests/review_mutants.py` (excerpts), `scratch/rp100/test_checkpoints.py`, `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` (§§8.1–8.4, 9.1, 11.2–11.3, 12.1–12.7, 13.1), and Amendments 1 (draft 6), 2 (draft 5), 4 (draft 3), and 6 (draft 4).
- **Commands run:**
  - `ls` / `grep` searches inside this folder for symbols, anchors and amendment references.
  - Pure-Python probe of `terminal._Entry.read` over 25 CR/CRLF/split/termios/limit/control-byte cases (with an in-process stub for `upms.delivery.escape`).
  - Pure-Python probe of `open_borders` logic over 5 synthetic cases (lone empty span, split run, E2 `Structural`, `And(absent, Not(present))`, rendering with `raw_truth=False`).
  - AST/text check confirming all 10 relevant mutant anchors in `tests/review_mutants.py` appear exactly once.
  - Pure-Python matrix probe of `lifecycle.Barrier.prepare` across 6 record kind/state combinations and 17 argument shapes for both author and another caller (with in-process stubs for DB/imports).
- **Not examined:** No database-backed tests or suites were executed (forbidden by the brief and no `psycopg` in `/usr/bin/python3` inside this folder); `tests/reference_chunker.py`, `tests/reference_markdown.py`, and `tests/test_reference_chunker.py` were not opened; real terminal windows, timing at 100,000 records, and unpatched study tools were not run.

---

## Closing Answers

- **Material findings from tools or agents:** No subagents were launched. All material findings from my probes and code reading are reported above as F-GB80-01 through F-GB80-09.
- **Realized results / null envelope:** This review did not run product test suites or prepare gate evidence; it ran three bounded pure-Python logic probes (terminal CR framing, `open_borders` truth logic, `lifecycle.Barrier.prepare` matrix) and one mutant-anchor check. Material areas not exercised include live PostgreSQL execution, full T145/T97/deletion suites, real terminal emulators, cross-scope release integration, timing at 100,000 records, and backup/restore paths.
- **Variants evaluated:** None beyond checking the single merged working state and the two diffs (`b79-repairs.diff`, `rp100-repairs.diff`); the synthetic probes varied inputs only, not software variants selected by outcome.
- **Recorded tensions against accepted authority:** Searched local `workplans/active/` records (D4 0.86, Amendments 1/2/4/6, Sol's B79 review, Claude's RP100 review) and repository instructions. Found the previously recorded open F-B79-01 (`SERIOUS CHALLENGE` on evidence 1.90 T145 vs D-248 marking) and F-RP100-04 (`confidence_range` in search). Hosted discussions, private deliberations, and records outside this disposable folder were not reachable.
