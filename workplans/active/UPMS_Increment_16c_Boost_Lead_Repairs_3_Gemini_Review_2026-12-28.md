# Review B83 of small edits by the lead (Gemini), and the lead's answers

28 December 2026 · SSDP 7.2.1 · Reviewer: Gemini Helium, high effort (AI, another model family than the author) · Author of the edits and of the answers: Claude (AI, Opus 5.6)

Codex was asked first; its content filter stopped the review midway, so Gemini did it (owner, 21 December 2026). An author cannot accept its own text: the answers below are the author's, not an acceptance. In the review only the level of headings and the breaks of long lines are changed.

## Answers

| Finding | Answer |
| --- | --- |
| F-GB83-01 | Repaired. Every part is now read through one stream (`checked_part`), also in the anchor test restore. It compares the digest before it looks at the child, and names one of the two causes when it opens, reads or ends. |
| F-GB83-02 | Repaired, with the reviewer's own proposal. `load_dump` feeds `pg_restore` through its input, so the digest is taken from the very bytes that it gets, and a copy is read once instead of twice. `check_part` is gone. |
| F-GB83-03 | Repaired with the same stream: a part that the manifest does not name is refused. |
| F-GB83-04 | Limit, as F-GB82-05: a load that fails although the copy is whole names the part without a cause. A test now holds that. |
| F-GB83-05 | Repaired: the page tests also ask for a continuation. The status of these pages is `budget_limited`, not `cut`. |
| F-GB83-06 | Limit: a record redacted twice, a border sign of an older identity, and the matches of the index of names. Amendment 8 point 1 names the cases that T145 must show. |
| F-GB83-07 | Repaired: "lost keys", and a part that opens and then cannot be read. |

New or re-aimed planted faults, each killed at the intended assertion: `gb82_a_bad_dump_is_loaded`, `gb83_a_failed_load_passes`, `gb83_the_anchor_hides_the_damage`, `gb83_a_read_fault_has_no_name`, `p101_skip_input_digest`, `p42r2_raw_kit_read`, `p107_a_lost_part_is_a_damaged_one`, `p107_a_damaged_part_is_a_lost_one`.

## Review: Review B83 · Small edits of the lead after review B82

**Verdict: NO-PASS**

The `escape` move is clean and the new `read_part` / `check_part` checks cover the ordinary restore, the ordinary test restore, source-version staging, payload repair, `keys()`, and `config/backup_config.json`. The verdict is **NO-PASS** because one post-validation reader—the anchor test-restore path in `_restore_anchor` and its `_PartStream` helper—still opens a part without `_checked`, omits `cause="unreadable"` and `cause="digest_mismatch"`, and returns early before checking the digest when `pg_restore` closes stdin early (`F-GB83-01`). In addition, calling `pg_restore` by path and re-hashing afterward leaves a two-read window and doubles I/O when streaming once via stdin
  through `_PartStream` would avoid both.

### Summary of the four questions

| # | Question | Result |
| --- | --- | --- |
| 1 | `scratch/restore.diff`: every post-validation read checked with both causes; TOCTOU window; less-exact or false refusals | **does not hold** |
| 2 | Cost of reading a large database copy twice; whether a cheaper, equally sure way exists | **holds with limits** |
| 3 | `scratch/escape.diff`: caller behavior and import cycles | **holds** |
| 4 | `scratch/tests.diff`: whether any changed test checks less or accepts a wrong program | **holds with limits** |

#### Question 1 coverage check (post-validation reads of backup parts)

Checked every reference to `.part(`, `.open_part(`, `.read_part(`, `.check_part(`, `.keys(`, `.root`, and `manifest["parts"]` across `src/upms/`:

- **Ordinary restore:** `restore_command.py:509` (`validated.keys()`), `restore_command.py:510` (`config/backup_config.json`), `restore.py:597` (`v.keys()`), `restore.py:598` (`log/log.bin` via `_source`), `restore.py:243-246` (`db/tenant.dump`, `db/canonical.dump` via `pg_restore` then `v.check_part`), `restore.py:251` (`v.keys()`), `restore.py:266` (`payloads/<unit>` via `_source`). All pass through `_checked`, though the dumps are read twice (`F-GB83-02`).
- **Test restore (ordinary):** `archive.py:1357-1360` (`pg_restore` then `v.check_part`), `archive.py:1465` (`v.keys()`), `archive.py:1475` (`payloads/<unit>` via `v.read_part`), `archive.py:1483` (`log/log.bin` via `v.read_part`). All pass through `_checked` (dumps read twice; unlisted-payload edge case in `F-GB83-03`).
- **Test restore (anchor launcher, `_restore_anchor`):** `archive.py:1398-1408` uses `v.open_part` and `_PartStream` directly — **gap** (`F-GB83-01`).
- **Restore of a source version:** `restore.py:637` (`v.keys()`, `_source("log/log.bin")`), `restore.py:646` (`_load(..., source_stage=True)`), `upgrade_source.py:465` (`selected.read_part("log/log.bin")`). All pass through `_checked` (dumps read twice). `upgrade_source.py:414` reads only the manifest digest and fetches bytes from `store.get`.
- **Repair of payloads:** `restore_command.py:436` (`validated.read_part(part)`). More exact than before (now emits `part="payloads/<unit>"` and `cause`).
- **Upgrade:** `upgrade_capture.py` checks `selected.manifest` and `selected.file_binding` and delegates to `verify_starting_cut`; `upgrade_fallback.py` and `backup.discover` only call `archive.validate` and read `manifest`/`archive_id`.
- **Encrypted parts:** `archive.py:815` (`keys()` calls `self.read_part(KEYS_PART)` before `pyrage.decrypt`); `payloads/*` all go through `read_part`.
- **False refusal of a right backup:** none found. Every member already passed SHA-256 in `_validate` (`archive.py:1301`), and `tests/test_restore.py:120` only updated a stale fixture whose rewritten dumps did not match its copied manifest.

#### Question 2 (avoiding the second read)

A cheaper and strictly stronger way already exists in this repository: **stream `v.open_part(part)` through `_PartStream` directly into `pg_restore`'s stdin** (with no filename argument), matching `_restore_anchor` (`src/upms/archive.py:1398-1406`) and `_restore_database` (`src/upms/upgrade_capture.py:481-492`). `pg_dump -Fc` is already loaded from stdin with `--data-only --disable-triggers --single-transaction` (`src/upms/gateb_b3_workload.py:617-619`).

- Reads each large dump **once** instead of twice (half the I/O).
- Uses constant buffer memory rather than reading the dump into RAM.
- Hashes the **exact bytes** passed to `pg_restore`, closing the TOCTOU window in `F-GB83-02`.
- Requires pumping stdout/stderr alongside stdin (to avoid pipe deadlocks) and draining `checked.require_digest()` before inspecting `returncode` or early close so a damaged dump is still reported as `cause="digest_mismatch"`.

#### Question 3 (`scratch/escape.diff`)

- `_LINE_CONTROLS` and `escape(text: str, keep: str = "") -> str` moved verbatim from `src/upms/delivery.py` to `src/upms/canonical.py:46-51`.
- `src/upms/canonical.py` imports only stdlib (`hashlib`, `json`, `re`) — zero local imports, so no import cycle is introduced.
- `src/upms/delivery.py:48` re-exports `from .canonical import escape`, so `delivery.escape` callers (`search.py`, `coordination.py`, `reads.py`, `history.py`, `overview.py`, `daemon.py`) and updated callers (`terminal.py` as `visible`, `mcp.py` as `escape`) receive the exact same function.
- No mocks or patches of `delivery.escape`, `delivery._LINE_CONTROLS`, `terminal.visible`, or `mcp.escape` exist in `src/` or `tests/` (outside the excluded reference files).
- Note: `terminal.py` is now free of `delivery.py`/`psycopg`, while `mcp.py:490` still has a deferred `from .delivery import Failpoints`.

---

### Findings

#### F-GB83-01 · must · Medium · `_restore_anchor` and `_PartStream` omit `unreadable` / `digest_mismatch` and skip the digest check on early close

- **Exact sentences & places:**
  - `src/upms/archive.py:1398-1408` — `source = stream.enter_context(v.open_part(part))` ... `if child.input_closed_early: raise UpmsError("archive_failed", reason="verification_failed", part=part)` ... `checked.require_digest()`
  - `src/upms/archive.py:1166-1172` — `if self.hash.hexdigest() != self.digest: raise UpmsError("archive_failed", reason="verification_failed", part=self.name)`
  - *(Related validation-time caller using the same `_PartStream`: `src/upms/archive.py:1077-1082`; line 1066 passes the path to `pg_restore` during validation without re-hashing.)*
- **Concrete case:**
  1. In an anchor test restore (`_restore_anchor`), if `db/tenant.dump` or `db/canonical.dump` is missing or unreadable on the selection fd, `v.open_part(part)` raises a raw `OSError` instead of `archive_failed reason=verification_failed part=<dump> cause=unreadable`.
  2. If the dump is damaged and `pg_restore` rejects it and closes stdin early, `if child.input_closed_early:` fires before `checked.require_digest()`, so no digest comparison runs and `cause="digest_mismatch"` is absent.
  3. Even when `pg_restore` consumes the full stream and accepts a damaged dump (e.g., trailing residue), `_PartStream.require_digest()` raises `archive_failed` without `cause="digest_mismatch"`.
- **How found:** Reasoned from `src/upms/archive.py:1156-1172, 1398-1408`.
- **Smallest repair:** Catch `OSError` around `v.open_part(part)` (and reads) to raise `UpmsError("archive_failed", reason="verification_failed", part=part, cause="unreadable")`; call `checked.require_digest()` before checking `child.input_closed_early` or `status != 0`; add `cause="digest_mismatch"` to `_PartStream.require_digest()`.

#### F-GB83-02 · limit · Medium · `pg_restore` and `v.check_part(part)` open the dump path separately (TOCTOU)

- **Exact sentences & places:**
  - `src/upms/restore.py:243-246` — `p = subprocess.run([... v.part(part)], ...)` followed by `v.check_part(part)`
  - `src/upms/archive.py:1357-1360` — `child = subprocess.run([... v.part(part)], ...)` followed by `v.check_part(part)`
- **Concrete case:** `pg_restore` opens `v.part(part)` by path, reads it, and exits; then `v.check_part(part)` opens the path a second time and hashes it. A single transient storage/page-level/DMA read error affecting the first read (while the second read returns the intact file) allows `pg_restore` to load corrupted bytes while `check_part` passes. An external file swap restoring a clean copy between the two opens has the same effect. (Conversely, a bit flip occurring *after* `pg_restore` reads clean bytes refuses the restore with `digest_mismatch`, which fails closed.)
- **How found:** Reasoned from `src/upms/restore.py:243-246` and `src/upms/archive.py:825-836, 1357-1360`.
- **Smallest repair:** Stream `v.open_part(part)` once through `_PartStream` into `pg_restore`'s stdin (as noted in Question 2), removing both the second full read and the gap between load and hash.

#### F-GB83-03 · limit · Low · `check_test_restore` can raise `KeyError` on an unlisted payload file

- **Exact sentence & place:** `src/upms/archive.py:835` (called from `src/upms/archive.py:1475`) — `if digest.hexdigest() != self.manifest["parts"][name]:` vs `return v.read_part(name), m["parts"].get(name) == digest`.
- **Concrete case:** Cannot occur for a valid archive (validated against `snapshot_payload_units`). If a corrupted database references a payload unit not listed in `manifest["parts"]` that nonetheless exists on disk under `root`, `v.read_part(name)` raises an uncaught `KeyError` instead of returning `matches=False`.
- **How found:** Reasoned from `src/upms/archive.py:835, 1475`.
- **Smallest repair:** Use `self.manifest["parts"].get(name)` in `_checked` (treating `None` as a mismatch) so the refusal stays an `UpmsError` with `cause="digest_mismatch"`.

#### F-GB83-04 · limit · Low · Target-database `pg_restore` failure still blames the archive part (unchanged from B82 F-GB82-05)

- **Exact sentences & places:**
  - `src/upms/restore.py:247-248` — `if p.returncode != 0: raise UpmsError("archive_failed", reason="verification_failed", part=part)`
  - `src/upms/archive.py:1361-1362` — `if child.returncode != 0: raise UpmsError("archive_failed", reason="verification_failed", part=part, detail="pg_dump")`
- **Concrete case:** When `v.check_part(part)` succeeds (the dump file is intact) yet `pg_restore` returns nonzero because of the target database, both sites still raise `archive_failed reason=verification_failed part=<dump>` with no `cause`. This is no less exact than before `restore.diff`, and remains the residual part of B82 `F-GB82-05`.
- **How found:** Reasoned from `src/upms/restore.py:247-248` and `src/upms/archive.py:1361-1362`.
- **Smallest repair:** Distinguish target-DB failures from archive failures when `check_part` (or `_PartStream.require_digest`) passes, if desired.

#### F-GB83-05 · limit · Low · `test_many_e1_parts` and `budget_leaves_parts` accept 4 items of 5 without checking for a budget cut

- **Exact sentences & places:**
  - `tests/test_search_waiting_db.py:323, 334` — `page, _ = self.page_with_matches(matches, min_items=4, **query)`
  - `tests/test_search_waiting_db.py:366` — `min_items=1 if tier == "E2" else 4, **query)`
  - `tests/test_search_waiting_db.py:273-281` — `page_with_matches` checks `min_items <= len(page["items"]) <= 5` and `total == 6`, but does not check `env["status"] == "cut"` or a continuation token.
- **Concrete case:** Relaxing `min_items` from `5` to `4` matches the pre-existing `test_many_a_parts` (line 301), because `STRUCTURE_LIMITS["recall"]` is `6000` (`src/upms/search.py:87`). However, because `page_with_matches` does not assert `env["status"] == "cut"` (or a `continuation_token` / structure usage near 6,000), a bug that silently dropped the 5th item while returning `status="complete"` with 4 of 6 matches for `page_size=5` would pass.
- **How found:** Reasoned from `tests/test_search_waiting_db.py:273-366` and `src/upms/search.py:87`.
- **Smallest repair:** In `page_with_matches`, assert that when `len(page["items"]) < min(5, len(matches))`, `env["status"] == "cut"` and a continuation token is present (and optionally that structure tokens are close to the 6,000 cap).

#### F-GB83-06 · limit · Low · `BordersOfARun` kills `WIDTH = 3`, but leaves the other B82 test gaps open

- **Exact sentence & place:** `tests/test_t145_db.py:912-966` (`BordersOfARun`).
- **Concrete case:** The new predicates `Phrase("xンテナの移")` and `Phrase("dockerコンテx")` (`tests/test_t145_db.py:949`) now catch a `WIDTH = 3` mutant (**reproduced by probe**: border 1 matches `xンテナの移` and border 0 matches `dockerコンテx` at `WIDTH = 3`, while both are `False` at `WIDTH = 4`). However, the remaining B82 `F-GB82-07` gaps are unchanged: no doubly-redacted record (`complete=False`), no stale `border_comparison != borders.IDENTITY`, and `Structural` assertions check only `result.border_spans` (not `matches`, `unevaluated_spans`, or the notice).
- **How found:** `WIDTH = 3` mutant reproduced via Python probe calling `borders.signs`/`borders.possible`/`borders.spelling`; remaining gaps reasoned from `tests/test_t145_db.py:912-966` and `src/upms/index.py:594, 609`.
- **Smallest repair:** Add a nested-redaction case, a stale-identity case, and full `Structural` result assertions.

#### F-GB83-07 · wish · Low · Two minor test-coverage nits in `test_deletion.py` and `test_restore.py`

- **Exact sentences & places:**
  - `tests/test_deletion.py:2528` — `(source, "open_part", "archive_failed", "verification_failed")` (replaces `(Path, "read_bytes", ...)`).
  - `tests/test_restore.py:751` — `("damaged keys", archive.KEYS_PART, damaged, ...)` has no matching `"lost keys"` row.
- **Concrete case:** Patching `open_part` tests `OSError` on open rather than during `part.read()`, though both sit inside the same `try ... except OSError:` block in `Validated._checked`. `test_restore.py` tests `Path.unlink` for payload, log, and dump, but only `damaged` for `keys/keys.age`.
- **How found:** Reasoned from `tests/test_deletion.py:2528` and `tests/test_restore.py:740-752`.
- **Smallest repair:** Optionally add a `"lost keys"` subtest in `test_restore.py`.

#### Notes on the other changed tests in `scratch/tests.diff`

- **`tests/test_skeleton.py:268-270`:** Stronger, not weaker. Previously it picked a `kind = 'release'` record (which under Amendment 7 point 7 returns `unsupported_in_slice`, or compared `new_id()` to `new_id()` if none existed). It now creates a record with `restriction_tags = ARRAY['embargo']` and asserts its refusal envelope matches an absent ID (`not_found_or_unauthorized`).
- **`tests/test_increment16b.py:35-36`:** Adds `return_value="/fixture/settings/upms/config.toml"` to mocked `cli.init` because `cli.py:985` runs `terminal.visible(path)`. Same assertions.
- **`tests/test_restore.py:120, 720, 725-785, 804`** and **`tests/test_upgrade_source.py:222, 243`:** Strictly stronger (refresh stale fixture digests, assert `cause`, and add `test_b81_...` covering lost/damaged parts, longer dump, and second read).
- **`tests/test_t145_db.py:204-249, 637-678, 814`:** `fits()` agreed with `borders.possible()` across all 14 probed border/query pairs. Changing `self.borders > 0` from `publish == MERGE and part.detected` to `part.detected` matches D-248 border signs keeping matching phrases undecided after `REBUILD`.

#### Pre-existing `SERIOUS CHALLENGE` (re-confirmed open)

**SERIOUS CHALLENGE (`F-B79-01`, unchanged by these diffs):** Evidence specification 1.90 T145's literal wording (*"any skipped exact-route input"* and *"every incomplete exact comparison"*) still conflicts with D4 §10.2 as amended by D-248 (leaving border-crossing spans undecided) and D2 §9.4. Route to the evidence owner (Amendment 8).

---

### Files read, commands run, and what was not examined

- **Files read:** `workplans/active/UPMS_Increment_16c_Boost_P107_Gemini_Review_2026-12-28.md`; `scratch/restore.diff`, `scratch/escape.diff`, `scratch/tests.diff`; `scratch/probes/restore_faults.py`, `scratch/probes/border_width.py`; relevant sections of `src/upms/archive.py`, `src/upms/restore.py`, `src/upms/restore_command.py`, `src/upms/upgrade_source.py`, `src/upms/upgrade_capture.py`, `src/upms/upgrade_fallback.py`, `src/upms/backup.py`, `src/upms/gateb_b3_helper.py`, `src/upms/gateb_b3_glue.py`, `src/upms/canonical.py`, `src/upms/errors.py`, `src/upms/cli.py`, `src/upms/borders.py`, `src/upms/index.py`; `tests/test_deletion.py`, `tests/test_increment16b.py`,
  `tests/test_restore.py`, `tests/test_search_waiting_db.py`, `tests/test_skeleton.py`, `tests/test_t145_db.py`; and `workplans/active/UPMS_D4_0_86_Amendment_7_Draft_3_2026-12-27.md` (lines 1–250).
- **Commands run:** Targeted `grep` searches inside `src/` and `tests/` (excluding the three forbidden files), one Python 3.10 AST check of relative imports for `canonical.py`, `terminal.py`, `mcp.py`, and `delivery.py`, two failed import checks (system Python is 3.10.12 without `psycopg` or `tomllib`), one probe comparing `borders.possible()` at `WIDTH = 4` vs `WIDTH = 3` on `xンテナの移` and `dockerコンテx`, and one probe comparing `test_t145_db.fits()` against `borders.possible()` on 14 cases.
- **Not examined:** No test modules or suites were run; no PostgreSQL, `pg_restore`, socket, or live restore was exercised; `tests/reference_chunker.py`, `tests/reference_markdown.py`, and `tests/test_reference_chunker.py` were not opened; nothing outside this folder was read; points of Amendment 7 other than point 7 and unrelated parts of the tree were not reviewed.

---

### SSDP 7.2.1 closing answers

- **Material findings (including from any tools or agents launched):** `F-GB83-01` (`must`) and `F-GB83-02` through `F-GB83-07` (`limit`/`wish`), plus the pre-existing open `SERIOUS CHALLENGE` `F-B79-01`. No agents were launched.
- **Realized results / gate evidence and null envelope:** I did not produce, run, or prepare gate evidence; I reviewed the three supplied diffs and ran short pure-Python probes. **Examined:** all post-validation backup-part readers across `src/upms/`, `escape` movement and imports, and all seven modified test files in `scratch/tests.diff`. **Not examined:** live PostgreSQL/`pg_restore`/selection-fd execution, test suites, live hosts, the excluded reference chunker/markdown files, and tree code unrelated to these diffs.
- **Variants evaluated:** None for the product (one supplied state reviewed). In the border-width probe, two widths (`4` and `3`) were checked against the two new `BordersOfARun` predicates to confirm the `WIDTH = 3` mutant is now rejected; selection criterion was differing boolean output (`WIDTH = 4` returned `False, False` for both; `WIDTH = 3` returned `True` for each on one border).
- **Recorded tensions against accepted authority:** Searched B82 (`UPMS_Increment_16c_Boost_P107_Gemini_Review_2026-12-28.md`), `UPMS_D4_0_86_Amendment_7_Draft_3_2026-12-27.md` (point 7), and the cited code paths in `src/upms/`. **Found:** pre-existing open `F-B79-01` (`SERIOUS CHALLENGE` between evidence 1.90 T145's literal wording and D4 §10.2 / D-248 / D2 §9.4), and `F-GB83-01` (incomplete digest/cause reporting in `_restore_anchor` / `_PartStream`). **Unreached:** hosted issues, external records, and ratification history outside this folder.
