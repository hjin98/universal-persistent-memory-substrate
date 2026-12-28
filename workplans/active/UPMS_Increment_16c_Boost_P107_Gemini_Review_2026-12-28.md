# B82: outside review of P107 and the worker repair

28 December 2026. Reviewer: Gemini Helium (high), after Codex's filter had blocked the review once. Text below is the reviewer's, unchanged. The answer of the lead (Claude) stands first.

**Lead's answer.**

| Finding | Class of the reviewer | Answer |
| --- | --- | --- |
| F-GB82-01 no call beyond 10,000 scheduled deletions | must | Limit. The list states the true total; nothing false is said. |
| F-GB82-02 80,000 rows in one frame | must | Rejected: `reads.fit_page` and `frame_fits` keep every page by direct entry inside one frame and give a token for the rest. The name of the call is a wish. |
| F-GB82-03 deletions confirmed by earlier code | limit | Limit. No store is in use. |
| F-GB82-04 damaged part without its cause | must | Accepted and repaired: `read_part` checks every part against the signed manifest, on both paths and on each read. |
| F-GB82-05 dumps without a cause | limit | Repaired: when the load of a dump fails, the part is checked and names its own fault. |
| F-GB82-06 looser form check in corrections | limit | Limit; nothing valid is refused. |
| F-GB82-07 sign width in T145 | must | Test sharpened (the fourth character on either side; planted fault). Gaps of nested redaction and a stale identity: limit of this test. The wording F-B79-01 goes to Amendment 8. |
| F-GB82-08, -09 | limit | Limits. |

---

# Review B82 · Repairs after review B81

**Verdict: NO-PASS**

Overall verdict is **NO-PASS** because damaged archive parts still lose their digest cause on the validated-selection path and on the second read of a test restore (`F-GB82-04`), a cut `scheduled_deletions` list has no way to fetch deletions past 10,000 or an 80,000-record deletion over CLI (`F-GB82-01`, `F-GB82-02`), and T145's border test still accepts a 3-character sign width and leaves the `SERIOUS CHALLENGE` `F-B79-01` open (`F-GB82-07`).

## Summary of the seven questions

| # | Question | Result |
| --- | --- | --- |
| 1 | Are F-B81-01 to F-B81-09 closed (scopes/rights races, scheduled-deletions cut, two-role survivor, pre-P107 confirmed deletions)? | **does not hold** |
| 2 | Form check before author for every record kind and form; any valid request newly refused? | **holds with limits** |
| 3 | Three answers of a restore whose copy fails (source, archive, new disk), ordinary and test restore | **does not hold** |
| 4 | T145: are the two post-result reference corrections right, and what wrong program does T145 still accept? | **holds with limits** |
| 5 | Log check: is anything besides the recovery-kit display excluded? | **holds** |
| 6 | Isolated text waits 4 s after each worker end: does D4's lengthening rule apply here? | **holds** |
| 7 | `worker._wrong_build`: right for all callers, and does the parent act rightly on each exit? | **holds with limits** |

### Status of F-B81-01 to F-B81-09

- **F-B81-01 (scope race):** Closed. `deletion.status_page` recomputes `scopes()` on each assembly and raises `release.Reassemble()` when a named restricted record sits outside `effective` (`src/upms/deletion.py:1726-1731, 1754-1760`). One rare residual case is noted in `F-GB82-09`.
- **F-B81-02 (rights):** Closed for the deletion's own scope. `_restricted_now` requires `"w"` on `row["scope_id"]` before disclosing late-tagged records (`src/upms/deletion.py:772-774`), matching `_require_restricted_owner` (`src/upms/deletion.py:820`).
- **F-B81-03 (size / cut):** **Not fully closed** — see `F-GB82-01` and `F-GB82-02`. Frame size at the chosen caps (10,000 deletions, 5,000 names, 32 per deletion) stays at 3.0–3.7 MB (36–44% of 8 MiB), `restricted_total` and `scheduled_deletions_total` are accurate, and `restricted_counts` counts named rows only (D-249 point 11).
- **F-B81-04 (two-role survivor):** Closed for new deletions (`_survivors` and `_effect_fields`, `src/upms/deletion.py:259-265, 407-408`); **limit** for pre-P107 confirmed deletions (`F-GB82-03`).
- **F-B81-05 (correction form check):** Closed for UTF-8, empty, non-string, file-type, size, and secret checks on `coordination` before `_may_replace` and before opening the old text. Small residual limits in `F-GB82-06`.
- **F-B81-06 (T145):** **Not closed** — `F-B79-01` remains open (`SERIOUS CHALLENGE`), and `BordersOfARun` still accepts wrong implementations (`F-GB82-07`).
- **F-B81-07 (restore answers):** **Not closed** — see `F-GB82-04` and `F-GB82-05`.
- **F-B81-08 (log scan):** Closed. `CONFIRMATION` regex exemption is gone, and `_kit_display()` matches only `upms.cli._show_recovery_kit` (`tests/log_custody.py:90-94`, `src/upms/cli.py:427-428, 480`).
- **F-B81-09 (rebuild retry test and RF1(d)):** Closed for keeping the two real open failures and following the body token with `cancelled` asserted. The fixed 4-second text wait does not violate D4 §3.1 (Question 6).

---

## Findings

### F-GB82-01 · must · Medium · No call to read scheduled deletions beyond 10,000

- **Exact sentence & place:** `src/upms/deletion.py:1825-1839` — `if total > SCHEDULED_DELETIONS: continue` and `return {"scheduled_deletions": listing, **({"scheduled_deletions_total": total} if total > len(listing) else {})}`. Compare D-247 (`workplans/active/UPMS_D4_0_86_Amendment_4_Draft_3_2026-12-27.md:78`): *"Apply this entitlement to tenant status, including scheduled-deletion listings, from first use."*
- **Concrete case:** With 10,001 scheduled deletions for the owner, `upms status` returns 10,000 entries and `"scheduled_deletions_total": 10001`, with **no `next_call`**, no offset/cursor, and no other command that lists the missing 10,001st deletion.
- **How found:** Reasoned from code and reproduced the missing field with a stdlib shape probe (12,000 deletions -> `scheduled_deletions_total: 12000`, no continuation field).
- **Smallest repair:** Add a continuation/cursor call (or an explicit paged `scheduled_deletions` query) whenever `total > len(listing)`, or state clearly in an amendment that `status` caps the listing and provide a paged list operation.

### F-GB82-02 · must · Medium · `deletion_status` cannot deliver an 80,000-row restricted deletion in one CLI frame, and `next_call` names only the MCP tool

- **Exact sentence & place:** `src/upms/deletion.py:1714` — `class_limit = CLASS_LIMITS["recall"] if caller.session_id else 1 << 30`; `src/upms/deletion.py:1836` — `item["next_call"] = {"tool": "upms_deletion_status", "args": {"deletion_id": identity}}`.
- **Concrete case:** Take the exact single-deletion case tested in `test_b81_the_longest_list_of_scheduled_deletions_fits_in_one_frame` (1 scheduled deletion with 80,000 restricted records). `status` shows 32 records and points to `upms_deletion_status` with `{deletion_id}`. A direct-entry owner (CLI — the only caller allowed to see tagged records) runs `deletion_status` with `class_limit = 1 << 30` and no `max_content`, so `status_page` puts all 80,000 rows in one frame (over 9 MB, exceeding `protocol.MAX_FRAME` of 8 MiB at `src/upms/protocol.py:29`) and fails to deliver the rest. Also `next_call` uses the MCP tool name `upms_deletion_status` rather than the CLI command `upms deletion-status --deletion-id <id>`, even though agents cannot see tagged rows.
- **How found:** Reasoned from `src/upms/deletion.py:1714, 1836`, `src/upms/cli.py:1142`, and `src/upms/protocol.py:29` (paired with B81's 9,280,153-byte figure for 80,000 rows).
- **Smallest repair:** Cap direct-entry `deletion_status` pages below `protocol.MAX_FRAME` (with `continuation_token` paging) so `next_call` truly walks all 80,000 rows; emit a CLI-usable hint or document the CLI mapping for `upms_deletion_status`.

### F-GB82-03 · limit · Medium · Pre-P107 confirmed deletions still lose the second role of a restricted survivor

- **Exact sentence & place:** `src/upms/deletion.py:798-803` — `effects = {ref: role for ref, (_, role) in surviving.items()}` followed by `effects.update(confirmed)`.
- **Concrete case:** A deletion confirmed before P107 had a restricted decision `D` that was both `authored_descendant` and `decision_basis` on the target. Because pre-P107 `snapshot()` skipped the duplicate restricted row, `selection["restricted_effects"][D]` stores only `"authored_descendant"` (a string). After P107, `effects.update(confirmed)` overwrites the live list `["authored_descendant", "decision_basis"]` with that single string, so `deletion_status` and `scheduled_deletions` still drop `"decision_basis"` for that pre-P107 confirmed row (while an untagged readable survivor in the same deletion shows both roles).
- **How found:** Reasoned from `src/upms/deletion.py:798-803` and `src/upms/deletion.py:1138-1142`.
- **Smallest repair:** When `ref` is still in `surviving` and `confirmed[ref]` is a single role that is already contained in `surviving[ref][1]`, keep `surviving[ref][1]` (or union them); use `confirmed[ref]` as the fallback only when a separate deletion has removed the link.

### F-GB82-04 · must · High · Damaged archive parts omit `cause="digest_mismatch"` on the `_selection_fd` path, in `keys()`, and in `check_test_restore()`

- **Exact sentences & places:**
  1. `src/upms/archive.py:827-829` — `if (self._selection_fd is not None and hashlib.sha256(data).hexdigest() != self.manifest["parts"][name]): raise UpmsError("archive_failed", reason="verification_failed", part=name)` (no `cause="digest_mismatch"`).
  2. `src/upms/archive.py:815-819` — `except (pyrage.DecryptError, ValueError): raise UpmsError("archive_failed", reason="verification_failed", part=KEYS_PART) from None` (no `cause="digest_mismatch"` when `keys.age` is damaged and `_selection_fd is None`).
  3. `src/upms/archive.py:1466-1475` — `check_test_restore()` calls `v.read_part(name)` directly for payloads and `v.read_part("log/log.bin")` directly for the log, without checking against `m["parts"][name]`.
  4. `src/upms/upgrade_source.py:465` — calls `selected.read_part("log/log.bin")` directly, hitting (1).
- **Concrete case:**
  - *(a)* On a validated archive opened with `_selection_fd` (from `src/upms/archive.py:1309`), tamper with `payloads/<unit>` or `log/log.bin` after validation. `restore._source()` calls `v.read_part()`, which raises `archive_failed` **without** `cause="digest_mismatch"` before `_source()`'s own check runs.
  - *(b)* In a test restore with `_selection_fd is None`, tamper with a payload or `log/log.bin` before the second read (`archive.check_test_restore`). `v.read_part()` returns the tampered bytes without checking `m["parts"][name]`. `_check_cut()` checks `m["parts"].get(name) == digest` (manifest vs DB, both unchanged!), gets `InvalidTag` on decrypt, and returns a report with `ok=False, mismatched=0, undecryptable=1` instead of raising `archive_failed ... cause=digest_mismatch`. `_check_log()` likewise returns `ok=False` instead of raising `archive_failed ... cause=digest_mismatch`. (`tests/test_restore.py` only tested `Path.unlink` on the second read, never corruption.)
- **How found:** Reasoned directly from `src/upms/archive.py:815-829, 1309, 1466-1475`, `src/upms/restore.py:215-220`, `src/upms/upgrade_source.py:465`, and `tests/test_restore.py`.
- **Smallest repair:** Add `cause="digest_mismatch"` to `src/upms/archive.py:829`, verify the SHA-256 of `name` against `self.manifest["parts"][name]` inside `read_part()` (or have `check_test_restore` and `keys()` verify `m["parts"][name]` via `_source`/digest check before decrypting/parsing), and add a damaged-part assertion for the second read in `test_restore.py`.

### F-GB82-05 · limit · Medium · `db/tenant.dump` and `db/canonical.dump` report no `cause` when missing or damaged

- **Exact sentence & place:** `src/upms/restore.py:242-246` — `pg_restore` reads `v.part(part)` directly and any nonzero return raises `UpmsError("archive_failed", reason="verification_failed", part=part)` with no `cause`.
- **Concrete case:** If `db/tenant.dump` or `db/canonical.dump` is deleted or altered after validation, the restore still blames the archive part without saying `cause=unreadable` or `cause=digest_mismatch` (and if `pg_restore` failed because of the new database, the answer still blames the archive part).
- **How found:** Reasoned from `src/upms/restore.py:242-246` (P107 report also notes `pg_restore` does not separate archive from target DB).
- **Smallest repair:** Read/verify the dump file via `_source(v, part, m["parts"][part])` (or check readability and SHA-256 before running `pg_restore`) so missing/corrupt dumps always carry `unreadable` / `digest_mismatch`.

### F-GB82-06 · limit · Low · Minor form-check asymmetries for `coordination` and `rendering`

- **Exact sentences & places:**
  1. `src/upms/lifecycle.py:99-109, 215-220` vs `src/upms/coordination.py:100-108` — `_new_text()` calls `capture._limits()`, which allows whitespace-only strings and `"\x00"`, whereas `coordination._string()` forbids both on creation.
  2. `src/upms/lifecycle.py:332-342` — for `rendering`, `capture.screen_fields(edit.edits)` checks UTF-8 and secrets before `edit.authorize()` and `reads._text()`, but `too_large` and `file_type` still run only on the assembled text after `reads._text()`.
- **Concrete case:** A session without closing rights sends a `coordination` replacement of `"   "` or `"a\x00b"`; `_new_text()` accepts it and records a conflict act, even though creation rejects those strings. No valid request is newly refused by `_new_text()` (it is strictly looser than `coordination._string()`).
- **How found:** Reasoned from `src/upms/lifecycle.py:99-109, 215-220, 332-342` and `src/upms/coordination.py:100-108, 594, 774`.
- **Smallest repair:** None required for correctness; optionally apply the same whitespace/`\x00` check for `coordination` replacements if you want creation and correction to match exactly.

### F-GB82-07 · must · Medium · T145's border test still accepts wrong implementations, and `F-B79-01` stays open

- **Exact sentences & places:**
  - `tests/test_t145_db.py:664-678` (`open_borders`), `tests/test_t145_db.py:912-965` (`BordersOfARun`), `src/upms/index.py:594, 609`, `src/upms/borders.py:10`.
- **Assessment of the two post-result reference corrections (Question 4):**
  1. **Rendering hit whose original stays open (`tests/test_t145_db.py:637-638`):** **Right.** Re-running `self.reference` over `spans - left` matches D4 §9.1 (*"Evaluate the formula per span"*) and `index_reference.match` (`src/upms/index_reference.py:252`). When an original span `O` is undecided at a border while its single-span rendering `R` evaluates `True` (e.g. `Not(crossing_phrase)`), emitting `R` with empty `match_ranges: ()` preserves the decided hit instead of silently dropping both `O` and `R`. *(Wish/wording note: `via: "rendering_insertion"` is the existing fallback in both `index.rendering_fact_without_ranges` and `index_reference.py:252`, even though D4 §9.4 phrases `via: rendering_insertion` as a match only in inserted text.)*
  2. **`"42"` beside `"#"` (`tests/test_t145_db.py:918, 949`):** **Right.** On `"a ticket #"` | `"42 is open"`, the sign is `("et #", False, "42 i")`. Under D4 §9.1 (Amendment 6, D-248), unrecorded references keep outer punctuation and a split must leave a nonspace on each side matching both flanks. `"42"` can only split as `"4" | "2"`, and `"4" != "#"`, so `"42"` cannot cross that border (`wait`, not `wait | ticket`); `"#42"` splits as `"#" | "42"` and does fit (`wait | ticket`).
- **Wrong programs that T145 still accepts:**
  1. **Sign width 3 instead of 4** (`src/upms/borders.py`: `WIDTH = 3`) — **reproduced by probe**: every predicate in `BordersOfARun` returns the exact same boolean at `WIDTH = 3` as at `WIDTH = 4` (`"xテナの移"` fails at character 3 on the left; nothing tests character 4).
  2. **Ignoring `complete` (nested redaction gap maps)** (`src/upms/index.py:594`) — `"cut"` is redacted only once, so `complete` is always `True`.
  3. **Ignoring `border_comparison == borders.IDENTITY`** (`src/upms/index.py:609`) — no case uses a stale comparison identity.
  4. In `BordersOfARun` (`tests/test_t145_db.py:958-960`), `Structural` assertions inspect only `result.border_spans`, not `matches`, `unevaluated_spans`, or the notice.
- **How found:** `WIDTH = 3` reproduced with a standalone Python probe of `borders.possible`; items (2)–(4) reasoned from `tests/test_t145_db.py` and `src/upms/index.py`.
- **Smallest repair:** Add a `BordersOfARun` case whose query matches chars 1–3 on one flank and mismatches char 4, a doubly-redacted record (`complete=False`), and a segment with a stale `border_comparison` identity.

**SERIOUS CHALLENGE (re-confirmed open):** `F-B79-01` against evidence specification 1.90 T145's literal wording (*"any skipped exact-route input"* and *"every incomplete exact comparison"*), which conflicts with D4 §10.2 as amended by D-248 (leaving border-crossing spans undecided) and D2 §9.4. Route to the evidence owner (Amendment 8). Note also that T145 parts (a), (b), and (c) have not been re-run under P107.

### F-GB82-08 · limit · Low · `worker._wrong_build` omits `code`, and `_serve_lane` treats startup vs loop Gate B refusals differently

- **Exact sentences & places:** `src/upms/worker.py:853-855`, `863-866`, `868/876`, `887`, `899`, `971-978`, `1042-1044`.
- **Concrete cases:**
  1. `_wrong_build` checks only `error.fields.get("reason") == "worker_build_mismatch"` without requiring `error.code == "schema_unsupported"`. Today `daemon.py:791` is the sole producer and sets `schema_unsupported`, so exit code is `3` and `_lasting()` exits `3` (not in `_END_REASON = {124, 125, 126, 127}`). If another error code ever reused that reason, `_run()` would return `1` instead of `3` (still stops `_lasting()`).
  2. The first `gateb_entry.admit(cfg)` in `_serve_lane()` (`src/upms/worker.py:863`) sits outside the `while True` retry loop, so a transient Gate B refusal such as `protected_transaction_held_by_b0d` there falls into `except Exception`, returns `False`, and exits `_lasting()` with `1`, whereas the same refusal inside the loop (`lines 868, 876`) retries.
  3. Permanent Gate B `schema_unsupported` refusals inside the loop (e.g., `host_memory_policy_violated`, `gate_b_reconciliation_advanced`, `src/upms/gateb_entry.py:936, 948`) retry forever instead of exiting (no invalid work runs, since `admit` blocks it, but the worker stays up logging `connection_unavailable UpmsError`).
- **How found:** Reasoned from `src/upms/worker.py`, `src/upms/daemon.py:790-791, 3281`, and `src/upms/gateb_entry.py`.
- **Smallest repair:** Check `error.code == "schema_unsupported"` in `_wrong_build`, and move the initial `gateb_entry.admit(cfg)` / `ObjectStore` setup inside the retry loop (or explicitly list which Gate B reasons are retryable).

### F-GB82-09 · limit · Low · `release._commit` checks `item_scopes` before `validate(txn)`

- **Exact sentence & place:** `src/upms/release.py:523-531` — `if not item_scopes <= set(scopes): raise UpmsError("release_unavailable")` runs before `validate(txn)`.
- **Concrete case:** If a record already listed in `restricted_records` during `build()` has its `home_scope` moved to a new scope between `build()` and `release.commit()`, `release._commit()` raises `release_unavailable` instead of letting `validate(txn)` raise `release.Reassemble()`. (No ordinary operation moves `home_scope`.)
- **How found:** Reasoned from `src/upms/release.py:523-531` and `src/upms/deletion.py:1754-1788`.
- **Smallest repair:** Run `validate(txn)` before raising `release_unavailable` on `item_scopes` when `rebuild=True` (or only when `deletion_metadata` is non-empty).

---

## Notes on Question 5 (log check) and Question 6 (4-second wait)

- **Question 5 (holds):** The `CONFIRMATION` regex exemption is removed. `_kit_display()` (`tests/log_custody.py:90-94`) requires both `f_globals["__name__"] == "upms.cli"` and `f_code.co_name == "_show_recovery_kit"`. Only `src/upms/cli.py:480` calls `_show_recovery_kit(offer["kit"])`. Both `test_process=False` (`tapped_write`, frame 2 is `_show_recovery_kit`) and `test_process=True` (`tapped_print` skips `tap.log`, and its inner `show()` calls `tapped_write` with frame 2 = `tapped_print`, outside `upms`) exclude only that call. *(Pre-existing and unchanged by P107: `tests/log_custody.py` does not tap raw `os.write(2, ...)` such as `worker._say`, and ignores ASCII words of ≤3 chars outside a 3-word run.)*
- **Question 6 (holds):** D4 §3.1 (`workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md:106`) says *"Repeated ends lengthen the pause before the next start, up to 30 s (initial default), and never stop the starts."* That governs restarting the `upms-worker` child process (`src/upms/worker.py:982-986`, 1 s to 30 s), not a single text's `retry_at`. D4 §22 (`line 1288`) delegates per-text retry and backoff. Keeping `attempts` at 2 (4 s wait) on an isolated text in `src/upms/index_jobs.py:1650-1663` obeys D-245 (counting only actual open failures in the rebuild) while `_lasting()` backs off repeated worker restarts.

---

## Files read, commands run, and what was not examined

- **Files read:** `workplans/active/UPMS_Increment_16c_Boost_Lead_Repairs_2_Sol_Review_2026-12-27.md`, `workplans/active/UPMS_Increment_16c_Boost_P107_Report_2026-12-27.md`, `scratch/p107-src.diff`, `scratch/p107-tests.diff`, `scratch/worker.diff`; relevant sections of `src/upms/deletion.py`, `src/upms/release.py`, `src/upms/delivery.py`, `src/upms/lifecycle.py`, `src/upms/capture.py`, `src/upms/authz.py`, `src/upms/coordination.py`, `src/upms/rendering.py`, `src/upms/checkpoint.py`, `src/upms/restore.py`, `src/upms/restore_command.py`, `src/upms/archive.py`, `src/upms/objectstore.py`, `src/upms/crypto.py`, `src/upms/errors.py`, `src/upms/daemon.py`, `src/upms/cli.py`, `src/upms/worker.py`, `src/upms/index_jobs.py`, `src/upms/borders.py`, `src/upms/e2.py`, `src/upms/index.py`, `src/upms/index_reference.py`, `tests/log_custody.py`, `tests/test_t145_db.py`, `tests/test_increment16c8a_db.py`; and cited clauses in `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md`, `UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md`, `UPMS_D4_0_86_Amendment_4_Draft_3_2026-12-27.md`, `UPMS_D4_0_86_Amendment_6_Draft_4_2026-12-27.md`, and `UPMS_D4_0_86_Amendment_7_Draft_3_2026-12-27.md`.
- **Commands run:** Targeted `grep` searches and two short Python 3 probes (one failed immediately because `psycopg` is not installed in the system interpreter; the second pure-stdlib probe computed `scheduled()` JSON frame sizes and checked `borders.possible()` across widths 1–4 for every `BordersOfARun` case).
- **Not examined:** No test modules or suites were run; no database, socket, PTY, live restore, or `pg_restore` process was exercised; `tests/reference_chunker.py`, `tests/reference_markdown.py`, and `tests/test_reference_chunker.py` were not opened; nothing outside this disposable copy was read; points 7, 9, and 12–14 of Amendment 7 were out of scope.

---

## SSDP 7.2.1 closing answers

- **Material findings (including from tools/agents):** All material findings are `F-GB82-01` through `F-GB82-09` above, plus the re-confirmed `SERIOUS CHALLENGE` `F-B79-01` on evidence T145. No agents were launched.
- **Realized results / gate evidence and null envelope:** I did not produce or prepare gate evidence; I reviewed the P107 and `worker` diffs and ran one pure-stdlib probe for `scheduled()` frame sizes and `BordersOfARun` sign-width sensitivity. **Examined:** the nine B81 findings, the two diffs, affected code paths, callers, and cited ratified clauses. **Not examined:** live PostgreSQL/socket tests, `ArchiveRestoreCommands`, full-scale paging, T145 parts (a)–(c), live hosts, or the forbidden reference chunker/markdown files.
- **Variants evaluated:** None for the product (one supplied state reviewed). In the border-width probe, four sign widths (4, 3, 2, 1) were compared against the 11 `BordersOfARun` predicate/border pairs solely to test mutant survival; selection criterion was exact agreement with the expected boolean table (`WIDTH = 4` and `WIDTH = 3` both matched all 11 pairs).
- **Recorded tensions against accepted authority:** Searched D4 0.86 (§§3.1, 9.1–9.6, 10.2–10.3, 22), Amendments 2 (vote 8c), 4 (D-247), 6 (D-248), and 7 (point 11), plus B81 and the P107 report. **Found:** open `F-B79-01` (`SERIOUS CHALLENGE` between evidence T145's literal sentences and D4 §10.2/D-248/D2 §9.4), and a minor tension between D4 §9.4's phrasing of `via: rendering_insertion` and the existing empty-range fallback in `index_reference.py:252`. **Unreached:** hosted issues, private discussions, and earlier ratification history outside this folder.

