# Review CM: Amendments 1 to 8 of D4 0.86 in the merged program (schema 51)

28 December 2026 · SSDP 7.2.1 · Outside review of the merged state (schema 51) against Amendments 1 (draft 6), 2 (draft 5), 3 (draft 5), 4 (draft 3), 6 (draft 4, marking phase), 7 (draft 3, leaving out point 9) and 8 (draft 3). Amendment 5 is set aside and binds nothing. Prior findings from reports `CA` to `CL` are not repeated.

---

## 1. Point-by-point table

| Amendment · Point | Place in `src/upms` | Test that would fail without it | Result |
| --- | --- | --- | --- |
| **A1 · 1** (W-11 refusal without request ID) | `daemon.py`, `delivery.py`, `release.py` | `tests/test_p92.py:455`, `tests/test_p74.py:280` | holds |
| **A1 · 2** (`barrier_deadline_failed`: sends + holders) | `release.py` | `tests/test_p47.py:837,892,1122,1262` | holds (not re-audited beyond tests/code refs) |
| **A1 · 3** (W-58 on build under review) | `search.py`, `analyzer.py`, `lifecycle.py:249-256` | `tests/test_increment16c8a_db.py:798-972` | holds |
| **A1 · 4** (W-64 two-sentence warning) | `overview.py`, `search.py` | `tests/test_hidden_changes.py:1653,1708,1750` | holds |
| **A1 · 5** (W-56 adopted search rules) | `analyzer.py`, `index.py` | `tests/test_increment16c8a_db.py:682-764`, `tests/test_p97.py:223` | holds |
| **A1 · 6(a)** (unproven restore loss wording on coverage + history) | `restore_coverage.py:27-76`, `reads.py:550`, `history.py:93,158`, `search.py:2608,3371`, `discover.py:602,658`, `overview.py:303,864` | `tests/test_p92.py:65,81,133,208` | holds |
| **A1 · 7** (deletion status, backups, protection, replies) | `deletion.py:1780-1790` (preserves recorded `complete` with copy holds) | `tests/test_p96.py:280` | holds (core/profile summaries not re-audited line by line) |
| **A1 · 8** (D-227 supplied all companions for core Q4) | Text reading rule only | — | not reached (no code change required) |
| **A2 · 1c** (prompt + `--yes` before setting a tag) | `scope_controls.py:84-135`, `daemon.py:1573-1595`, `cli.py:921-928,1192-1208` | `tests/test_p96.py:38,653,683` | holds |
| **A2 · 1d** (agents set no tags) | `coordination.py:753,857-863`, `daemon.py:1814` | `tests/test_p96.py:32,670` | holds |
| **A2 · 2a/b** (restore from folder + fixed warning) | `backup.py:2409-2444`, `restore_command.py:375-391,883,1077`, `restore.py:108-113` | `tests/test_p96.py:66` | holds |
| **A2 · 4** (preview names a left-over coordination key) | `deletion.py:33,446-468,655,678` | `tests/test_p96.py:645,922` | holds |
| **A2 · 5a** (never-store token borders beside other scripts) | `capture.py:94-100,144-163`, `lifecycle.py:345` | `tests/test_capture.py:106` | holds |
| **A2 · 5b** (no never-store check on redaction replacement) | `lifecycle.py:260-290` (`_replacement` not called) | `tests/test_capture.py` (not fully read) | holds |
| **A2 · 6a–c** (daily limits exclude local models) | No daily counter in `src/upms/` | none explicit for 150 searches/day | **F-GCM-06** (evidence gap) |
| **A2 · 6d/e** (corpus envelope warning, owner-only, saves continue) | `resources.py:16-55`, `daemon.py:1095-1097` | `tests/test_p96.py:938` | **F-GCM-02**, **F-GCM-06** |
| **A2 · 7a** (session gaps without session name; `expand` predecessor gap) | `search.py:2691-2721`, `reads.py:461-478` | `tests/test_p96.py:1019` | holds |
| **A2 · 7b** (preview/status data lists + text counts per page) | `deletion.py:470-472,671,696,1869` | `tests/test_p96.py:789,897` | holds |
| **A2 · 8a** (suppression holds through correction/redaction) | `authz.py:452-465,515` (joins on `logical_id`) | `tests/test_lifecycle.py:217,309` | holds (new post-correction/redaction steps not verified in test body) |
| **A2 · 8b** (`correct` on closed coordination record / `curate`) | `lifecycle.py:112-122,213-221,451` | `tests/test_lifecycle.py:414` | holds |
| **A2 · 8c** (lost text twice in this rebuild does not block switch) | `index_jobs.py:38-39,584-585,861,898,943,1388-1485,1665-1695` | `tests/test_p96.py:1038-1154` | **F-GCM-04** |
| **A2 · 9** (segments of another version alone make no gap) | `index.py:928-931`, `e2.py:225-233`, `search.py:1733-1736` | `tests/test_p86.py:368` | **F-GCM-01** |
| **A2 · 10a** (`language_tags: deferred_contained`) | `capture.py:889,1014` | `tests/test_contained_restore_db.py:230,709`, `tests/test_increment16c8e_db.py:564` | holds |
| **A2 · 10b** (built-in formats shown by `explain-capture`) | `capture.py:94`, `daemon.py:1067-1072` | `tests/test_capture.py:106` | holds |
| **A2 · 10c** (continuation allowed/ignored/refused args) | `search.py:2223-2226`, `daemon.py:889-896` | `tests/test_increment11b_db.py:1047,1254` | holds |
| **A3 · 1** (stops inside paths/addresses/numbers end no sentence) | `lang.py:99,106,342` (`I-12/v3`) | `tests/test_p97.py:94,200,620` | holds |
| **A3 · 3** (notice for `AND`/`NOT` per passage) | `search.py:594-596,1384-1385,3571,3635,3727` | `tests/test_p97.py:111`, `tests/test_p98.py:216` | holds |
| **A3 · 4a** (language filter `zh` admits `zh-Hans`/`zh-Hant`) | `search.py:836-863,2316-2319`, `discover.py:96-100` | `tests/test_p97.py:60,174,510,523` | holds |
| **A3 · 4b** (full-width formula signs; curly quotes refused) | `search.py:263-305,2642` | `tests/test_p97.py:72,538` | holds |
| **A3 · 4c** (hint beside absence statement) | `search.py:3582,3633,3726` | `tests/test_p97.py:135,151` | holds |
| **A3 · 4d** (W-56 underscore beside Chinese tests) | `analyzer.py`, `index.py` | `tests/test_p97.py:223` | holds |
| **A4 · 1** (owner deletes own tagged record; ends before 2nd human) | `authz.py:66-76,208-261,412-420,524-557`, `deletion.py:297-385,766-838,1090-1155,1904-1934` | `tests/test_p96.py:119,317,361,430,454,601-620,711-870,1183` | holds |
| **A4 · 2a** (search words warning on preview, status, redact + retry) | `deletion.py:30-32,671,696,1783-1784,1869`, `daemon.py:1889-1893`, `restore.py:1764` | `tests/test_p96.py:897-921` | **F-GCM-06** (evidence gap) |
| **A6** (border entry + marking phase; reading not yet due) | `borders.py`, `index.py:137-172,415-427,565-645,722-745,864-865,915`, `e2.py:364-434`, `worker.py:678-690`, `purge.py:222-275`, `lifecycle.py:276-280`, `search.py:720-745,1493,1974,2934,3606,3735` | `tests/test_p97.py:251-434,568-601`, `tests/test_p98.py:61-184`, `tests/test_t145_db.py:920-1010` | holds (marking phase) |
| **A7 · 1** (no route searches checkpoint reference lists; whole citation; absence line) | `checkpoint.py:22-23`, `lexical.py:212,230`, `index_jobs.py:1353`, `chunks.py:362-375`, `similarity.py:113,258-271`, `search.py:121,882,978,3025-3085,3166-3250,3389,3463-3478,3583,3725`, `deferred_language.py:59,105,255` | `tests/test_p103.py:95,218,305,479` | **F-GCM-05** |
| **A7 · 2** (`authority_basis_ref` visibility + legacy non-ID) | `coordination.py:1339-1370` | `tests/test_p103.py:352` | holds |
| **A7 · 3** (`get_evidence` basis direction) | `history.py:16,139-141` | `tests/test_p103.py:393` | holds |
| **A7 · 4** (renew reviewed binding after restore) | `restore.py:1880-2025`, `cli.py:748-797,964`, `daemon.py:1218-1224` | `tests/test_p104.py:15,37` | holds |
| **A7 · 5** (only escalated calls draw on task 30 s) | `search.py:2338,2354-2375,2496-2523`, `discover.py:659`, `overview.py:899`, `escalation.py:194-206` | `tests/test_increment11e_repair_db.py:85` | holds |
| **A7 · 6** (stopped replies = possible exposure; check 4 needs begun send) | `coordination.py:386-413`, `deletion.py:1730-1738` | `tests/test_p104.py:119` | holds |
| **A7 · 7** (history withheld markers; `expand` `unsupported_in_slice`) | `history.py:15,303-312,380-390,417-424`, `reads.py:123-126` | `tests/test_p105.py:34,55,111` | holds |
| **A7 · 8** (unknown restore gap end on affected replies, offers, status) | `restore_coverage.py:32-76`, `coordination.py:974-1011`, `deletion.py:653,1830,1870` | `tests/test_p92.py:226,286,320,338,355` | holds |
| **A7 · 9** (replaced standby/mirror) | Left out per brief | — | skipped (per brief) |
| **A7 · 10** (cancelled deletion drops outside-copy line) | `deletion.py:1788-1790` | `tests/test_p104.py:161` | holds |
| **A7 · 11** (own tagged record shows deletion effect + visible counts) | `deletion.py:400-425,698,868-875,1843,1870,1926` | `tests/test_p96.py:187,256,280,566,711` | holds |
| **A7 · 12** (`expand` marks support unassessed in data + text) | `reads.py:354,634`, `delivery.py:265-269` | `tests/test_p105.py:80` | holds |
| **A7 · 13** (240-byte prefix quote + `value_truncated: true`) | `overview.py:203-205,585-590,1759`, `coordination.py:1041,1184-1188` | `tests/test_p105.py:140` | holds |
| **A7 · 14** (escape C0/C1/DEL/U+2028/U+2029/bidi; keep joiners) | `canonical.py:45-51`, `delivery.py:262`, `terminal.py:30,275`, `cli.py:1069,1196` | `tests/test_p105.py:163,258,276,296,361` | holds |
| **A8 · 1** (T145 accepts exact same undecided border spans) | `tests/test_t145_db.py:920-1010` | `tests/test_t145_db.py:920,983` | holds |
| **A8 · 2** (grouped restore warnings; individual on owner status) | `restore_coverage.py:32-76`, `restore.py:2094`, `overview.py:1324` | `tests/test_p92.py:381` | **F-GCM-06** (minor evidence gap) |
| **A8 · 3** (`checkpoint_part` column + view + capture + correction) | `db/migrations/0051_checkpoint_part.sql`, `capture.py:893`, `lifecycle.py:238,673-674`, `history.py:326-336` | `tests/test_p103.py:218,409` | **F-GCM-03** |
| **A8 · 5** (scheduled deletions caps 10,000 / 5,000 / 32 + totals + paging) | `deletion.py:25,1800-1895,1904-1934` | `tests/test_p96.py:489,526,961` | **F-GCM-06**, **F-GCM-07** |

Note: A8 points 4, 6a and 6b had no vote and change no text; today's rules stand.

---

## 2. Findings

### F-GCM-01 · Medium · must · Incompatible E1 segment still reported `unevaluated` when `delta` fails
- **Exact sentence (Amendment 2 vote 9, D4 §9.3):** "a segment of another version alone makes no gap. Eligible spans without usable coverage of the plan's own version are scanned from canonical text under that version, or reported unevaluated (R6 item 4, T146)."
- **Location:** `src/upms/index.py:928-931` (and surfaced via `src/upms/search.py:758-763`).
- **Concrete case:** A scope holds an older E1 segment (e.g., analyzer version `"2"`), and the plan runs under version `"3"`. All eligible spans go to `delta` (`coverage(..., include_incompatible=True)`), so `rows` for the old segment is empty. If one span in `delta` is unreadable (a lost text under Amendment 2 vote 8c) or `delta` hits `work_budget`, `out.delta.status` is `"unevaluated"`. Line 930 then records `Part("unevaluated", 0, "analyzer_version")` for the old segment, adding a spurious skipped row blaming `"analyzer_version"` (with 0 spans) alongside the real delta cause. Both `src/upms/e2.py:231-233` and `src/upms/search.py:1733-1736` avoid this by ignoring empty/unassigned incompatible segments.
- **Status:** Reasoned from source.
- **Smallest repair:** In `src/upms/index.py:928-931`, return `Part("evaluated", 0)` when `segment.version != plan.version` and `not rows` (matching lines 932-934).

### F-GCM-02 · Low · limit · `protected_payload_bytes` counts tombstoned bytes while the other two envelope counts exclude them
- **Exact sentence (Amendment 2 vote 6d/e, D4 §16):** "Corpus envelope of core §14.2: 100,000 live event revisions; 1 million live canonical records; 10 GiB of protected payloads ... While one is over, it adds: 'This store is beyond its pilot limit...'"
- **Location:** `src/upms/resources.py:30-48`.
- **Concrete case:** A user saves a 9.5 GiB event, deletes it (tombstone written, barrier cleared), and saves 1 GiB of new text before physical purge completes (e.g., while waiting on a copy or the 24-hour target). `live_event_revisions` and `live_canonical_records` drop immediately because both filter out tombstoned rows. `event_bytes` (line 31) and `column_bytes` (lines 40-44) have no tombstone filter, so `protected_payload_bytes` reports 10.5 GiB and emits `PILOT_WARNING` until `purge.py:293` physically deletes the `canonical.event` row.
- **Status:** Reasoned from source.
- **Smallest repair:** Either apply the same tombstone `FILTER` to `sum(e.payload_bytes)` (and sealed tables) if the bound means live bytes, or clarify in D4 §16 that `protected_payload_bytes` counts unpurged protected bytes on disk. (The current text omits "live" before "protected payloads," so this is a wording/code mismatch, not a data defect.)

### F-GCM-03 · Low · limit · `open_span` legacy `notation` mapping is not gated on `e.channel = 'task_checkpoint'`
- **Exact sentence (Amendment 8 point 3, D4 §5.2):** "Checkpoint spans are marked `retained` or `reference_list`. Only `retained` is searchable in a checkpoint."
- **Location:** `src/upms/db/migrations/0051_checkpoint_part.sql:10,15,21-22`.
- **Concrete case:** Line 16 gates `retrieval_eligible` on `e.channel IS DISTINCT FROM 'task_checkpoint'`, so a non-checkpoint span stays searchable. However, `legacy(part)` (lines 21-22) checks only `s.notation` without checking `e.channel = 'task_checkpoint'`. If any non-checkpoint span ever stored `notation` equal to `'checkpoint_retrieval_v1'` or `'checkpoint_reference_list_v1'`, the view would mask `notation` to `NULL` and expose `checkpoint_part` as `'retained'` or `'reference_list'`. Also, migrated pre-51 checkpoints keep `canonical.span.checkpoint_part = NULL` and rely on the view mapping their old `notation` values dynamically (nothing backfills the new column).
- **Status:** Reasoned from SQL migration.
- **Smallest repair:** Gate `legacy(part)` on `CASE WHEN e.channel = 'task_checkpoint' THEN ... END` in the next migration (no change needed for already-applied step 51 unless a backfill is desired).

### F-GCM-04 · Low · limit · Lost-text switch checks at most 4 candidate revisions and only each revision's first span
- **Exact sentence (Amendment 2 vote 8c, D4 §9.5):** "A span whose text failed to open twice in this rebuild does not hold back the switch if another text of the same scope can be read at the check that decides it; this also holds when the index key is rotated (§9.6)."
- **Location:** `src/upms/index_jobs.py:1388-1403` (`_readable_stage`).
- **Concrete case:** A scope has 100 notes; 4 notes whose revisions happen to appear first in `pending.span_ranges` have lost payloads (each already failed twice in this rebuild), while the other 96 notes are readable. `_readable_stage` stops at `if len(tried) >= 4: return False`, blocking both the rebuild and any index-key rotation indefinitely. Similarly, if a revision's first span (`ranges[0][0]`) is unreadable while a later span in the same revision is readable, it skips the revision without checking further spans.
- **Status:** Reasoned from source.
- **Smallest repair:** Remove or raise the 4-revision stop (or document the cap in D4 §9.5), and keep checking later revisions in `pending` until one opens.

### F-GCM-05 · Medium · must · Tier A segment version was not bumped for Amendment 7 point 1
- **Exact sentence (Amendment 7 point 1, D4 §10.8):** "No route searches a checkpoint's reference lists (`evidence_refs`, `decision_refs`, `obligation_refs`, `artifact_refs`), for any reader. They are in no index, vector, match or count. ... Serve only indexes built to this rule."
- **Location:** `src/upms/embedding.py:71-75` and `src/upms/similarity.py:261-263`.
- **Concrete case:** E1 (`analyzer.VERSION = "3"`) and E2 (`eq.VERSION = "3"`) reject older-version segments, but `embedding.VERSIONS[1]` kept its identity `"span_windows"`. A pre-A7-pt-1 tier A segment containing vectors built from a checkpoint's reference lists passes `segment.version != version.identity` and continues to be served. For unmarked pre-51 checkpoints, `open_span.retrieval_eligible = false` prevents those vectors from matching at query time via `locator.survives(surviving)`, and merges drop them (`worker.py:725`), **but** the reference-list vectors remain inside a served tier A segment on disk until an explicit rebuild — contradicting "They are in no index, vector..." and "Serve only indexes built to this rule."
- **Status:** Reasoned from source.
- **Smallest repair:** Either bump `embedding.VERSIONS[1]`'s identity (requiring a tier A rebuild, matching D4 §10.8) or record a checkpoint-rule version flag on `canonical.segment` so pre-A7-pt-1 tier A segments are not served until rebuilt.

### F-GCM-06 · Medium · limit · Evidence 1.90 witnesses checked more weakly than ratified text asks
- **Locations and concrete gaps:**
  - **W-114 (`tests/test_p96.py:897-921`, A4 vote 2a):** Checks only CLI direct entry. Does not compare responses *with* vs *without* a matching search, does not test an agent session, does not check `complete` or `cancelled` states, and for `redact` checks only JSON `envelope["result"]["search_words_notice"]` (not text, though `acknowledge` returns a bare/JSON envelope).
  - **W-112 (`tests/test_p96.py:938-959`, A2 vote 6d/e):** Tests the three totals at `count - 1`, `count`, `count + 1` with owner-only visibility, but does not verify saves continue past the bound until quota/reserve refuses, does not push a total over its bound with a tagged record *alone*, does not check that an agent's own answers are unchanged when the bound is passed, and does not test admitting a second human or replaying a prior status answer.
  - **W-129 (`tests/test_p96.py:526-565`, A8 point 5):** Exercises the three default caps (`10,000`, `5,000`, `32`), frame fit and slot turnover using mocked `conn`, `_row`, `_status_access` and `_restricted_now` rather than real rows (note that direct-entry paging at `tests/test_p96.py:961-1015` *does* use 80,000 real DB rows).
  - **W-122 (`tests/test_p92.py:381-428`, A7 pt 8 / A8 pt 2):** Checks `deletion_status` only for the owner (not an agent session), and raises `initial_allowance` to `10**6` to run all 9 MCP surfaces under one task (per-call `class_limit` and `structure_limit` are still asserted).
  - **W-103 (A2 vote 6a–c), W-106 (A2 vote 9):** No test matching W-103's 150 searches with a query vector in one day was found in `tests/`. `tests/test_p86.py:368` covers incompatible tier A segments only, not E1/E2 with a lost span and failed query embedding as W-106 specifies.
- **Status:** Reasoned from reading the test files (no test suites run).
- **Smallest repair:** Add the missing assertions/fixtures in the corresponding test files before closing those Appendix B rows.

### F-GCM-07 · Low · wish · `scheduled` `next_call` uses the MCP tool name on a CLI-only status reply
- **Exact sentence (Amendment 8 point 5, D4 §12.6):** "giving exact authorized totals for cuts and the direct-entry `deletion_status` call to page all restricted records of a listed deletion whose names were cut."
- **Location:** `src/upms/deletion.py:1928` vs `src/upms/cli.py:854` and `src/upms/daemon.py:2647`.
- **Concrete case:** `upms status` is CLI-only, and its output emits `"next_call": {"tool": "upms_deletion_status", "args": {"deletion_id": ...}}` (which `tests/test_p96.py:553,983` assert verbatim). The CLI subcommand spelling is `upms deletion-status <deletion_id>`. A person reading `upms status` has to map the tool name to the kebab-case CLI command.
- **Status:** Reasoned from source.
- **Smallest repair:** Keep `next_call` as tested, and note the `upms deletion-status` subcommand mapping in the CLI help/README.

---

## 3. Cross-amendment seams

- **Checkpoint marks (A8 pt 3) × A1, A2, A6, A7:** Clean across `capture.py:893`, `lifecycle.py:238,673-674`, `history.py:326-336`, `deferred_language.py:59,105,255`, `search.py:882,978,1384,3166-3250,3389` and `chunks.py:362-375`. Because omitted `reference_list` spans break contiguity (`span_no` and byte range), `borders.runs` (`borders.py:124-135`) never joins across a reference list; `PASSAGE_NOTICE` counts only admitted `retained` spans; `search.py` and `overview.py` escape bidi controls in checkpoint projections via `render()`. Minor issues: **F-GCM-03** (`legacy(part)` not gated on channel) and **F-GCM-05** (tier A version not bumped).
- **Exact borders (A6) × old index build, rotation, rebuild (A2 pts 8c, 9):** `index.py:610` and `purge.py:227` both require `border_comparison == borders.IDENTITY`; old segments, missing/damaged entries, key-lease expiry, split runs and incompatible versions all degrade safely to `signs = None` (marking borders `span_border`). `worker.py:678-690` builds borders only when every span in the run succeeded. `purge.py:222-275` re-encrypts only intact entries for complete surviving runs under the replacement segment's AAD. Issues: **F-GCM-01** (empty incompatible E1 segment blames `"analyzer_version"` when delta fails) and **F-GCM-04** (`_readable_stage` stops after 4 revisions).
- **Border marking (A6) × redaction, correction, restore, CLI:** `lifecycle.py:276-280` and `borders.py:109-113` preserve and remap redaction gaps across repeated redactions, marking nested pre-51 legacy maps `complete = False` so borders cannot exclude across them. Language/tag corrections bump `analysis_generation`, moving the span out of the segment so `all(owners.get(s.ref) == part for s in run)` fails and borders stay possible. `search.py` (`3606,3735`) and `overview.py` (`1425-1426`) emit `borders.NOTICE` in both data and text. There is no user-facing `export` command in `src/upms/` (only internal `crypto.export_scope_keys`).
- **Tagged deletion (A4 pt 1, A7 pt 11, A2 pts 1c/1d, A8 pt 5) × held page, copy list, purge:** `_retained_keys` (`deletion.py:452`) lists a readable key only when `label == "coordination"` (ordinarily readable), excluding tagged targets whose label is `["coordination"]`. `_status` (`deletion.py:1730-1738`) uses `readable_revisions(..., include_deleted=True)` without `own_deletion=True`, so releases that held tagged targets are not disclosed. When a second human is admitted, `pilot_owner()` (`authz.py:66-76`) turns `False`: `deletion_status`, `receipt_page` and `scheduled` withdraw tagged metadata while `purge.py` finishes established purges. `outside_notice` drops at `complete` and `cancelled`, and `SEARCH_WORDS` / `SEARCH_EXCEPTION` appear at every state.
- **Overload rules (A2 pts 6a–c, 6d/e; A7 pt 5; A8 pts 2, 5) × counts and gaps:** Only escalated calls draw on the task's 30 s (`search.py:2354`, `discover.py:659`, `overview.py:899`, `escalation.py:194`). No daily call/token counter exists. `restore_coverage.gap_lines` groups 60 gaps of each wording into 3 lines while `restore.py:2094` keeps individual lines on owner `upms status`, and `overview.py:1324` reserves room for them. `scheduled` enforces `10,000` / `5,000` / `32` with exact totals and `next_call` (minor: **F-GCM-02** on `protected_payload_bytes`, **F-GCM-07** on CLI spelling).

---

## 4. After an upgrade or a restore

- **Pre-51 checkpoints (`0051_checkpoint_part.sql`):** Legacy `notation` values (`checkpoint_retrieval_v1`, `checkpoint_reference_list_v1`) map dynamically to `checkpoint_part` and `retrieval_eligible` in `canonical.open_span` while hiding them from `notation`. Unmarked older checkpoints (`notation = NULL`, `checkpoint_part = NULL`) have `retrieval_eligible = false` and are excluded from search and rebuilds (matching A8 point 4). See **F-GCM-03** and **F-GCM-05**.
- **Pre-A6 segments and border entries:** Missing `border_comparison` or mismatched `borders.IDENTITY` yields `entries = {}`, so all multi-span runs degrade safely to `span_border` (`index.py:610`, `purge.py:227`).
- **Pre-A3 plans and continuations:** `search.COMPILER_VERSION` is `"7"`. Old continuations are refused (`search.py:2187`, `discover.py:629`, `overview.py:731`); authorized reissues recompile under version `"7"` (`search.py:2195`).
- **Pre-A7-pt-2 `authority_basis_ref`:** Non-identity legacy values become `"authority basis unavailable"` without lookup (`coordination.py:1355`).
- **Pre-A2-pt-1c `restriction_tag` log entries:** Entries without `consent` replay cleanly (`scope_controls.py:124`); new direct-entry calls require `confirmation_token` (`daemon.py:1576`).
- **Pre-A1-pt-7b / A7-pt-10 / A4-pt-2a deletions:** Already-recorded `complete` stays `complete` even with copy holds (`deletion.py:1780`); `cancelled` drops `outside_notice` (`deletion.py:1788`); `SEARCH_EXCEPTION` and `SEARCH_WORDS` are added on read for older rows too (`deletion.py:1783-1784`).
- **Pre-A7-pt-8 / A8-pt-2 `restore_record` rows:** `restore_coverage.gap_lines` handles `unproven_acknowledged`, known `gap_interval`, unbounded/degenerate `gap_interval`, and pre-schema-19 proven archive restores via `unresolved_copy.archive_time`.
- **Pre-A7-pt-13 hub excerpts:** `overview.py:585-590` re-quotes events whose stored `projection_version` differs and sets `value_truncated: true` if `len(encoded_excerpt) < size`.
- **Pre-A2-pt-8c `index_retry` rows:** Prior un-prefixed `isolated` rows do not match `REBUILD_TEXT_FAILURES` (`"rebuild:" + reason`) and are reset to `attempts = 1` on a new rebuild failure (`index_jobs.py:1682-1686`).

---

## 5. Files read, what was run, and what was not examined

- **Ratification records and drafts read in full:** `UPMS_Owner_Ratification_D4_0_86_Amendment_{1,2,3,4,6,7,8}_*.md` and `UPMS_D4_0_86_Amendment_{1_Draft_6,2_Draft_5,3_Draft_5,4_Draft_3,6_Draft_4,7_Draft_3,8_Draft_3}_*.md`.
- **Prior conformity reports scanned (headings/finding IDs only, to avoid duplicates):** `UPMS_Increment_16c_D4_0_86_Conformity_CA` to `CL`.
- **Source files read (selected ranges or whole):** `src/upms/db/migrations/0051_checkpoint_part.sql`, `0001_canonical.sql` (`restore_record`), `0003_restore.sql` (grep), `0019_restore_assembly.sql` (grep); `checkpoint.py`, `borders.py`, `canonical.py`, `terminal.py`, `resources.py`, `restore_coverage.py`; sections of `analyzer.py`, `authz.py`, `backup.py`, `capture.py`, `chunks.py`, `cli.py`, `coordination.py`, `daemon.py`, `deletion.py`, `delivery.py`, `discover.py`, `e2.py`, `embedding.py`, `escalation.py`, `history.py`, `index.py`, `index_jobs.py`, `lang.py`, `lexical.py`, `lifecycle.py`, `overview.py`, `purge.py`, `reads.py`, `restore.py`, `restore_command.py`, `scope_controls.py`, `search.py`, `similarity.py`, `worker.py`.
- **Test files inspected (selected ranges or grep):** `tests/test_p86.py`, `test_p92.py`, `test_p96.py`, `test_p97.py`, `test_p98.py`, `test_p103.py`, `test_p104.py`, `test_p105.py`, `test_t145_db.py`; targeted greps across `tests/test_*.py` and `tests/review_mutants.py`.
- **What was run:** One short standalone pure-Python probe (`python3 -c`) verifying `canonical.escape` (all named bidi/control chars escaped, ZWNJ/ZWJ preserved), the exact `NEVER_STORE` regexes from `capture.py:94-100` (CJK, underscore, ASCII neighbor cases), and the exact `_SENTENCE_END` regex from `lang.py:99` (`docs/v1.2/notes.txt`, `?lang=en!draft. `, CJK non-space). Two earlier import attempts stopped on missing `psycopg` / `lingua-language-detector` in the system Python environment. No test modules, no suites, no database, no parallel work, no other agents.
- **Not examined:** `tests/reference_chunker.py`, `tests/reference_markdown.py`, and `tests/test_reference_chunker.py` were not opened. Amendment 7 point 9 (replaced standby/mirror) and `src/upms/secondary_custody.py` were left out per brief. The full bodies of D4 0.86, Evidence 1.90, Core 6.35, Annex 6.33, D1 1.22, D2 1.18, and Profile 0.61 were not read beyond the amendment excerpts. Full `test_p47.py`, `test_p74.py`, `test_capture.py`, `test_lifecycle.py`, `test_contained_restore_db.py`, `test_increment16c8a_db.py`, `test_hidden_changes.py`, `test_p103.py`, `test_p105.py`, and `gateb_*` files were not read line by line. Runtime/database behavior was not executed; every finding above is reasoned from source (apart from the three pure-Python regex/escape checks).

---

## 6. Required closing answers

- **Material findings:** Seven findings are reported above (`F-GCM-01` to `F-GCM-07`): two Medium `must` (`F-GCM-01`, `F-GCM-05`), one Medium `limit` (`F-GCM-06`), three Low `limit` (`F-GCM-02`, `F-GCM-03`, `F-GCM-04`), and one Low `wish` (`F-GCM-07`). No other agents or subagents were launched.
- **Realized results / gate evidence and null envelope:** This review examined source code, test definitions and one standalone pure-Python check of regex/escape logic; it did **not** run database tests, test suites, benchmarks or prepare gate evidence. **Null envelope:** Examined the exact text of Amendments 1, 2, 3, 4, 6, 7 (except point 9) and 8 against the merged `src/upms/` files and selected `tests/test_*.py` files listed in §5, plus pure-Python behavior of `canonical.escape`, `NEVER_STORE` regexes and `_SENTENCE_END`. Did **not** examine live execution, PostgreSQL queries/plans, concurrency/timing races, KMS/backup/restore execution, Gate B code, Amendment 7 point 9, the excluded reference files, or full upstream manuals.
- **Multiple variants evaluated:** No competing code or design variants were evaluated or selected. Two earlier `python3 -c` commands exited on missing third-party packages (`psycopg`, `lingua-language-detector`), after which the single successful pure-Python probe tested the literal regexes and `canonical.escape` directly.
- **Accepted authority and recorded tensions:** I checked the owner ratification records for Amendments 1 to 8 (D-244 to D-250) and the `CA`–`CL` conformity report headers. I could **not** read the full bodies of D1 1.22, D2 1.18, Core 6.35, Annex 6.33, Profile 0.61, D4 0.86, Evidence 1.90, `history/SEMANTIC_EVOLUTION.md`, or the individual `Sol_Review` / `Claude_Review` files, so I did not exhaustively search those texts for recorded tensions. Within what I examined, I found no new `SERIOUS CHALLENGE` requiring a D1/D2/D3 rewrite; the two wording-versus-implementation tensions noted are **F-GCM-02** (`protected_payload_bytes` omitting "live") and **F-GCM-05** (A7 point 1 saying "Serve only indexes built to this rule" without specifying whether tier A requires a version bump alongside E1/E2).
