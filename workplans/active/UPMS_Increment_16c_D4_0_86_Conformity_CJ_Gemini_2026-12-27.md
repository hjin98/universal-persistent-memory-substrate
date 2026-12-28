# Second-round conformity review (CJ): merged program vs. texts in force

**Reviewer:** Gemini Helium (outside reviewer) · **Protocol:** SSDP 7.2.1 · **Base:** disposable copy of merged state of 27 December 2026 (no git).

**Texts in force checked:** D4 0.86 (`workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md`) with Amendment 1 Draft 6 (`workplans/active/UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md`, all eight points with 6(a), D-244), D-242/D-243 ratification records, prior conformity reviews `CA`–`CI`, and repair reports `P80`–`P84`, `P86`–`P88`, `P90`. Proposed Amendments 2–5 were ignored.

> **Section-numbering note:** The brief groups the four parts using labels that differ slightly from D4 0.86's headings. The table below maps each examined topic to its actual D4 0.86 section numbers.

---

## Verdicts by part

1. **Part 1 — `get_history`, `get_evidence`, `expand`, `discover`, budgets, estimates and recovery calls (D4 §§10.5–10.10):** **does not hold** (F-CJ-01, F-CJ-02, F-CJ-03, F-CJ-04, F-CJ-06).
2. **Part 2 — correction, redaction, suppression, deletion previews, states and texts (D4 §§12.2–12.7):** **holds with limits** (F-CJ-08, F-CJ-09; note F-CJ-01 also affects checkpoint projection under §12.2 and §12.6).
3. **Part 3 — command line, MCP server, release and send, backup and restore dialogs (D4 §§13, 14, 19, 20):** **holds with limits** (F-CJ-05; D-244 point 6(a) is recorded as pending code change, not a new defect).
4. **Part 4 — failure behaviour and configuration (D4 §§17, 18, and §14.2 failure/dependency rules):** **holds with limits** (F-CJ-07; F-CJ-03 also touches task budget failure enforcement).

---

## Section summary table

| D4 0.86 § | Subject | Result |
| --- | --- | --- |
| §10.5 | Response structure, waiting spans, rendering | Holds for areas checked; see F-CJ-08 for `deletion_status`/`delete_preview` text |
| §10.6 | Task budgets and escalation | **F-CJ-03** (must) |
| §10.7 | `discover` filters, re-issue, pages, cap statuses | **F-CJ-04** (must); empty-store recovery and session binding hold |
| §10.8 | `expand`, `get_history`, `get_evidence`, layers | **F-CJ-01** (must), **F-CJ-06** (limit) |
| §10.9 | Continuations and snapshot binding | **F-CJ-02** (must) |
| §10.10 | Context bounds, recovery calls, direct-entry frame fit | **F-CJ-09** (limit); `delete_preview` and `discover` recovery calls hold |
| §12.2 | Checkpoints | **F-CJ-01** (must) via `expand`; dead `checkpoint.latest` noted |
| §12.3 | Correction (language tag, bare `zh`, coordination) | Holds for paths read (prior F-CC-01/F-CC-02 repaired in P81) |
| §12.4 | Suppression | Holds (`lifecycle.suppressed` checks across logical record revisions) |
| §12.5 | Redaction and long-redaction opening | Holds for paths read; lost-reply retry reuses durable result |
| §12.6 | Deletion previews, `preview_ref`, confirmation, status, outside-copy attestation | **F-CJ-08** (limit), **F-CJ-09** (limit); `preview_ref` argument guard holds; owner-only vs. agent release filtering holds |
| §12.7 | Purge scheduler and lost parts | Not reached beyond reading lines 1–250 of `src/upms/purge.py` |
| §13.1 | Release records, size-only accounting, `release_unavailable` | **F-CJ-01** (must, missing cited refs in `expand`); accounting and `bare_entry` lists hold |
| §13.2 | Release rights, `begin_send`/`end_send`, barriers, fences | **F-CJ-05** (limit, internal disagreement with §13.3 callers on cancelled/fenced rights) |
| §13.3 | Exposure ancestry | **F-CJ-05** (limit) |
| §14.1–§14.2 | Recovery log, log-first, pending/refusal/deadline precedence | Holds for paths read (`logged.py`, `daemon.py`) |
| §14.4 step 4 | Restore line and unproven-gap wording | Restore line holds; `restore_coverage.gap_lines` still uses interval wording — **already recorded as pending code change in D-244 §2** |
| §14.5 | Backup dialogs, protection statement, L0 line | Holds for paths read (`backup.py`, `cli.py`, `daemon.py`) |
| §14.6–§14.7 | Containment, restore review/resolve, credential replacement | Not reached in full; `daemon.py` handlers and `cli.py` dialogs read |
| §17 | Configuration file and attaching config identity to evaluations | **F-CJ-07** (limit); TOML validation and `config_apply` hold |
| §18 | Typed errors and CLI refusal printing | Holds for paths read (`errors.py`, `daemon.py`, `cli.py`); `restore_unproven` interval prints cleanly |
| §19 | MCP tool surface, send-owner framing, token budgets | Holds (`config=1` 1,974 tokens, `config=2` 2,000 tokens, `upms_procedure` 175 tokens; no headroom left on `config=2`) |
| §20 | Command line front end and interactive confirmations | Holds for paths read; `cli.py` writes released answers under 1 s timer before `end_send` |

---

## Findings

### F-CJ-01 · High · must · leak
**`expand` of a task checkpoint leaks unreadable record IDs, fails to mark deleted links `"input deleted"`, and omits readable cited records from the release record.**

- **Sentence in force:** D4 §7.2 (unreadable records are not disclosed), §12.6 ("Authored descendants are not deleted; their links render 'input deleted'"), and §13.1 ("computes the exact set of released revisions, spans and hub lines, and commits a release record... before handing the response to its send owner").
- **Where:** `src/upms/reads.py:508`, `src/upms/reads.py:610`, `src/upms/reads.py:627`, `src/upms/reads.py:659`.
- **What happens:** For `task_checkpoint` events, `expand` calls `checkpoint.attributed(...)` instead of `checkpoint._shown(...)` / `checkpoint.project(...)`. Unlike `overview.py:457` and `history.py:358`, `checkpoint.attributed` leaves every ID in `evidence_refs`, `decision_refs`, `obligation_refs`, and `artifact_refs` untouched. `expand` then renders the raw document into `content` and `item["checkpoint"]`, and commits `Content(..., items=[revision], ...)` without the readable cited source IDs.
- **Concrete case:** A checkpoint cites one readable record and one record later restricted with tag `opaque`. A direct `expand` on the restricted record returns `not_found_or_unauthorized` (same as a random ID). Expanding the checkpoint at `index`, `excerpt`, or `full` returns the restricted record's exact `revision_id` in both `item["checkpoint"]["confirmed_work"][1]["evidence_refs"]` and `output["content"]`. Meanwhile, the readable cited record's `revision_id` is absent from the release record's `released_revisions`.
- **Evidence:** **Reproduced** (`scratch/probes/cj_db.py`, `test_checkpoint_projection_and_release`).
- **Who is wrong:** The program. (Note: P87 fixed own-word non-ID references inside `checkpoint._shown`, which `expand` never calls.)
- **Smallest repair:** Project checkpoints in `reads.expand` with `checkpoint._shown` / `checkpoint.project`, and pass the returned readable `sources` list (not just `[revision]`) as `Content.items` on both the complete and cut return paths.

### F-CJ-02 · Medium · must · untrue/missing answer
**A continued `get_history` (and `get_evidence`) page silently moves to a newer snapshot position.**

- **Sentence in force:** D4 §10.9 ("Continuation tokens are authenticated encryptions bound to principal, session, plan, snapshot and page position; they expire after 1 h and are revalidated against current eligibility on use").
- **Where:** `src/upms/history.py:72-73` (and the token issued with `position=position` at `src/upms/history.py:119`).
- **What happens:** Page 1 embeds `position` in the continuation token. On page 2+, `history.get` ignores `token.position` and queries `SELECT last_position FROM upms_meta.tenant` fresh. Because the change fingerprint hashes only the rows of that one `logical_id` (or `item`), any unrelated write between pages leaves the fingerprint unchanged while advancing the returned `snapshot` token with no refusal or warning.
- **Concrete case:** A record has 7 revisions. Page 1 of `get_history` returns `snapshot` position `93`. Another session writes an unrelated note. Page 2 using page 1's continuation token succeeds and returns `snapshot` position `103` with no notice that the snapshot moved.
- **Evidence:** **Reproduced** (`scratch/probes/cj_db.py`, `test_history_continuation_changes_snapshot`).
- **Who is wrong:** The program.
- **Smallest repair:** On continuation pages in `history.get`, read `position = token.position` instead of querying `last_position`, and filter `_revisions`/`_evidence` queries by `commit_position <= position` (or refuse with `position_unsatisfied` when a continuation cannot serve the original snapshot).

### F-CJ-03 · Medium · must · broken sentence in force
**Normal (non-escalated) `discover`, `get_context` retrieval, and `search` ignore and never draw down the task's 30 s engine-time budget.**

- **Sentence in force:** D4 §10.6 ("Each session has a **task budget** (**initial default**: 30 s of engine time and 50,000 reference tokens of returned content per `task_ref`, configurable)... A plan whose estimate exceeds the remaining task budget returns `escalation_required{estimate, approval_ref}`").
- **Where:** `src/upms/escalation.py:195-198` (returns `yield cap` when `grant.get() is None`, never checking `engine_remaining` or calling `reserve_engine`/`settle_engine`); callers `src/upms/discover.py:607` and `src/upms/overview.py:865`; and `src/upms/search.py:2309` (`charge = approved is not None and not reserve_failed`).
- **What happens:** The `engine_used_ms` column on `canonical.task_allowance` is only checked and updated when an escalation grant is already active. Ordinary calls with a `task_ref` run with the full per-call engine cap even when the task's engine allowance is already zero.
- **Concrete case:** With `delivery.initial_engine_ms = 0`, calling `discover` with `task_ref="CJ-zero-engine"` still invokes `discover.count` with `budget = 0.2` and reports `execution.status = "complete"`.
- **Evidence:** **Reproduced** for `discover` (`scratch/probes/cj_db.py`, `test_budget_exhausted_discover_still_counts`). **Reasoned** for `overview.py:865` and `search.py:2309`.
- **Who is wrong:** The program (unless D4 §10.6 intends the 30 s engine budget to govern escalated calls only, in which case D4 §10.6 should be narrowed).
- **Smallest repair:** In `escalation.engine_window` and `search.py`, bound normal task calls by `engine_remaining(delivery, caller, allowance)` and reserve/settle `engine_used_ms` in `canonical.task_allowance` (offering `escalation_required` when zero remains).

### F-CJ-04 · Medium · must · broken sentence in force
**`discover.count` downgrades already-completed scopes to `lower_bound` when another scope hits a cap, and omits unreached scopes instead of reporting `unknown` with `null`.**

- **Sentence in force:** D4 §10.7 ("Where a cap stopped the count, a scope that was counted to its end keeps its exact sizes, 0 included; a scope in which the count stopped states `lower_bound` with the number counted so far; a scope that was not reached states `unknown` with `null`, never 0.")
- **Where:** `src/upms/discover.py:321-323` and `src/upms/discover.py:379`.
- **What happens:** `discover.count` computes a single global `status = "exact" if not skipped else "lower_bound"` and stamps it onto every returned cell, including scopes that finished completely before the cap fired. When a scope is never reached (`stop() is not None` at line 321), it appends a `skipped` entry and emits no row with `status: "unknown", value: null`. By contrast, `discover.unexplored` (`src/upms/discover.py:422-427`) already implements per-scope `exact`/`lower_bound`/`unknown`. Also, `discover.count` wraps `_coordination` in `search._metadata_window`, but not its main E0 span loop.
- **Concrete case:** With two readable scopes where scope A finishes completely and scope B hits `work_budget`, scope A's counts are reported as `lower_bound` instead of `exact`, and if scope B was never entered its row is omitted rather than shown as `unknown` with `value: null`.
- **Evidence:** **Reasoned** from source (not run with a multi-scope injected deadline).
- **Who is wrong:** The program.
- **Smallest repair:** Track `completed` and `active` scopes in `discover.count` (mirroring `discover.unexplored`), assign `exact`/`lower_bound`/`unknown` per scope, emit `value: null, status: "unknown"` for unreached scopes, and run the E0 span loop inside `search._metadata_window`.

### F-CJ-05 · Medium · limit · SERIOUS CHALLENGE (tension in D4 §§13.1–13.3) / internal contradiction
**A `release_right` cancelled (or fenced) before `begin_send` counts as exposure in notes, decisions, and `get_evidence`, while `deletion_status` excludes it.**

- **Sentences in force:** D4 §13.1 ("A committed release record proves that UPMS released the content, not that anyone received or read it") and §24 R-6 ("a crash between commit and write counts the content as released") sit beside §13.2 ("`held`, `committed` → `cancelled` | The reader, before sending"; "`fenced`: ... gets `release_revoked` and writes nothing; the release record gets an attributed `revoked` control"; "bytes already sent, including from `aborted` rights, are reported as prior exposure by their release records").
- **Where:** `src/upms/release.py:889-901` (`releases_covered` applies no `release_right.state` filter), called by `src/upms/capture.py:591` (`released_classes`), `src/upms/coordination.py:393` (`_decision_exposure`), and `src/upms/history.py:434` (`_evidence`). By contrast, `src/upms/deletion.py:1341` (`_status`) explicitly filters `rr.state IN ('sent', 'sending', 'uncertain', 'aborted')`.
- **What happens:** The program gives opposite answers for the same release. `capture.released_classes`, `coordination._decision_exposure`, and `history._evidence` treat a `cancelled` or `fenced` release right as exposure (tainting later notes with `R`, counting as decision exposure, and listing `"input deleted"` in evidence after deletion). `deletion_status` omits that exact release from its outside-release list.
- **Concrete case:** Expand an R-class source; cancel its `release_right` before `begin_send` (state is `cancelled`, zero bytes left UPMS). Saving a new note immediately inherits `source_classes = ["M", "R"]`.
- **Evidence:** **Reproduced** (`scratch/probes/cj_db.py`, `test_cancelled_send_is_included_as_exposure`).
- **Who is wrong:** **SERIOUS CHALLENGE to D4 §§13.1–13.3.** D4 needs to say explicitly whether `cancelled` and `fenced` rights (which provably stopped before `begin_send`) count as exposure:
  - If **yes** (every committed release record counts), then `deletion.py:1341` is wrong to exclude `committed`, `cancelled`, and `fenced`.
  - If **no** (only `sent`, `sending`, `uncertain`, `aborted`, plus `committed` for an unobserved crash per R-6 count), then `release.releases_covered` (`src/upms/release.py:889`) is wrong to include `cancelled` and `fenced`.
- **Smallest repair:** Once D4 picks one rule, align `release.releases_covered` and `deletion._status` to share the same `release_right.state` predicate.

### F-CJ-06 · Low · limit · broken sentence in force
**`get_history` at `detail: full` does not serve rendering bodies (`body: "not_served_in_slice"`), and `expand` refuses renderings with `not_found_or_unauthorized`.**

- **Sentence in force:** D4 §10.8 (`get_history` `full`: "Whole revisions"; `expand` `full`: "The whole revision"). Reading `I-124` in `src/upms/README.md:431` discloses `body: not_served_in_slice`, but only `I-118` and `I-214` (Amendment 25) were ratified into force — not `I-124`.
- **Where:** `src/upms/history.py:253` (sets `item["body"] = NOT_SERVED` for `kind not in ("event", "coordination")`) and `src/upms/reads.py:120` (`WHERE ... AND r.kind = 'event'`).
- **Concrete case:** Add a rendering on a span. Calling `get_history(..., detail="full")` returns `interpretation: "interpretation, unconfirmed"` and `body: "not_served_in_slice"` with no text (it does honestly state why the text is missing). Calling `expand` on that rendering returns `{"error": "not_found_or_unauthorized"}`, indistinguishable from a missing or restricted record.
- **Evidence:** **Reproduced** (`scratch/probes/cj_db.py`, `test_rendering_full_history_and_expansion`).
- **Who is wrong:** Either D4 §10.8 should ratify `I-124` as a Slice 1a-core limit (and distinguish `expand` refusal or serve renderings there), or the program should project rendering bodies in `_body` and `expand`.
- **Smallest repair:** Ratify `I-124` if renderings are deferred; otherwise add rendering projection to `history._body` and `reads.expand`.

### F-CJ-07 · Low · limit · missing requirement
**Effective `instance_config` and `scope_config` revision identities are not attached to evaluation records (`plan`, `release`).**

- **Sentence in force:** D4 §17 ("Every effective configuration is stored as a `scope_config` or instance configuration revision, attributed and committed, and its identity is attached to every evaluation record (core §14.2).")
- **Where:** `src/upms/discover.py:387` (`record_plan` omits config revision/digest); no references to `instance_config` or `scope_config` appear in `src/upms/search.py`, `src/upms/discover.py`, `src/upms/overview.py`, `src/upms/reads.py`, `src/upms/history.py`, or `src/upms/release.py`.
- **Concrete case:** Running `discover` stores a `canonical.plan` with fields `['class', 'filters', 'home_scope', 'operation', 'principal', 'root_plan', 'scopes', 'session', 'snapshot_position']` and a `canonical.release` row; neither contains the latest `canonical.instance_config` revision or digest.
- **Evidence:** **Reproduced** for `discover` (`scratch/probes/cj_db.py`, `test_configuration_identity_not_attached_to_discover_plan`). **Reasoned** for `scope_config` and the other read operations.
- **Who is wrong:** The program.
- **Smallest repair:** Record the active `instance_config` revision number/digest (and applicable `scope_config` revision numbers) on `canonical.plan` (and `canonical.release` for reads without plans).

### F-CJ-08 · Low · limit · incomplete text rendering
**`deletion_status` text rendering omits the required outside-copy warning line (and copy/surface/release details), keeping them in JSON only; `delete_preview` text rendering omits items, bulk flag, and delay.**

- **Sentence in force:** D4 §12.6 ("Until then, `deletion_status` carries the line 'Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key.'") and §10.5 (text rendering carries required limitations). (This extends CB's F-CB-02 pattern, which P82 fixed for `get_history` and `get_evidence`, not for `deletion_status` or `delete_preview`.)
- **Where:** `src/upms/deletion.py:1386` (JSON sets `outside_notice`) vs. `src/upms/deletion.py:1442` (text prints only `DATA_NOTICE`, `"Deletion " + state`, and `limitations`); `src/upms/deletion.py:532` (`_opened_page` text prints only `DATA_NOTICE`, `NOTICE`, and `limitations`).
- **Concrete case:** An agent reading only the text part of `deletion_status` for a `managed_complete` deletion sees `Deletion managed_complete` without the outside-copy warning line.
- **Evidence:** **Reasoned** from source.
- **Who is wrong:** The program.
- **Smallest repair:** Append `summary["outside_notice"]` when non-null to `deletion_status`'s text rendering (and bulk/delay summary lines to `delete_preview`'s text rendering).

### F-CJ-09 · Low · limit · edge-case frame bound
**Direct-entry `delete_preview` bypasses `frame_fits` and hard-caps at 5,000 rows per page.**

- **Sentence in force:** D4 §10.10 (direct entry is not bound by class token limits, only by the transport frame limit — as P82 implemented via `reads._fit_frame` for `get_history`, `get_evidence`, `expand`, and `deletion_status`).
- **Where:** `src/upms/deletion.py:536` (`end = min(len(rows), start + 5000); if bound == 1 << 30: fitted = (end, page(end))`).
- **Concrete case:** A direct-entry deletion preview with >5,000 visible items truncates a single call at 5,000 without calling `reads.fit_page`/`_fit_frame`, or if 5,000 serialized items exceed the 8 MiB `MAX_FRAME` it fails framing instead of paginating down to what fits.
- **Evidence:** **Reasoned** from source.
- **Who is wrong:** The program.
- **Smallest repair:** Call `reads.fit_page(delivery.sizer, bound, start, end, page)` unconditionally (which delegates to `_fit_frame` when `bound >= NO_LIMIT`).

---

## Ratified change still pending (not counted as a new finding)

- `src/upms/restore_coverage.py:23-35` (`gap_lines`) emits `"records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)"` rather than the §12.7 wording for unproven intervals required by **D-244 point 6(a)**. `src/upms/restore.py:1985-1990` already emits the §12.7 wording for the restore line itself. Per D-244 §2, updating `restore_coverage.gap_lines` and its tests is already tracked as pending work.

## Places where code can go without breaking a sentence (wish, max 3)

1. `src/upms/checkpoint.py:96` (`checkpoint.latest`): unused anywhere in `src/upms/` (superseded by `checkpoint.latest_rows` in `src/upms/overview.py:1004`), and it only inspects `LIMIT 1` without skipping unreadable or suppressed checkpoints.
2. `src/upms/daemon.py:2126` (`op_expand` error handler): passes raw `args.get("task_ref")` and omits `max_content` to `_refusal` (unlike `op_get_history`, `op_search`, `op_discover`, `op_explain_access`); `_refusal` re-validates `task_ref`, so no sentence is broken today.
3. `src/upms/mcp.py`: `tools(configuration=2)` is **exactly 2,000** reference tokens (`config=1` is 1,974; `upms_procedure` is 175) — zero headroom for any future schema text.

---

## Files read, probes run, and what was not examined

- **Texts read:** `workplans/active/UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md`, `workplans/active/UPMS_Owner_Ratification_D4_0_86_Amendment_1_2026-12-27.md`, `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` (lines 514–1356 covering §§10.4–10.10, 11.1–11.3, 12.1–12.7, 13.1–13.3, 14.1–14.7, 15, 16, 16.1, 17, 18, 19, 20, 21, 22, 23, 24), headers/findings summaries of `Conformity_CA`–`CI` and `P80`–`P84`, `P86`–`P88`, `P90`, and `src/upms/README.md` (checked `I-70`, `I-124`).
- **Source read:** `src/upms/discover.py`, `src/upms/history.py`, `src/upms/reads.py`, `src/upms/escalation.py`, `src/upms/checkpoint.py`, `src/upms/delivery.py`, `src/upms/release.py`, `src/upms/rendering.py`, `src/upms/lifecycle.py`, `src/upms/opening.py`, `src/upms/deletion.py`, `src/upms/mcp.py`, `src/upms/config.py`, `src/upms/errors.py`, `src/upms/cli.py`, `src/upms/client.py`, `src/upms/restore_coverage.py`, plus targeted ranges of `src/upms/purge.py` (1–250), `src/upms/capture.py` (575–625), `src/upms/coordination.py` (370–420), `src/upms/overview.py` (850–890), `src/upms/search.py` (2290–2335, 2465–2530), `src/upms/daemon.py` (790–1047, 1060–1400, 1550–1670, 1740–1794, 1855–2135, 2400–2435, 2450–2750), `src/upms/backup.py` (2570–2631), `src/upms/logged.py` (445–560), `src/upms/restore.py` (1965–2004), and `scratch/probes/cj_db.py`, `scratch/probes/run_cj`.
- **Probes run (single runs, no test suites):**
  1. `bash scratch/probes/run_cj scratch/probes/cj_db.py -v` — 8/8 witness tests ran and exited 0 in 24 s. Key outputs:
     - `zero task engine allowance; actual discover window = 0.2`
     - `restricted ref present at three layers; readable cited ref absent from release`
     - `history positions 93 103`
     - `cancelled before begin_send; subsequent note nevertheless inherits R`
     - `discover plan fields: ['class', 'filters', 'home_scope', 'operation', 'principal', 'root_plan', 'scopes', 'session', 'snapshot_position']`
     - `test_rendering_full_history_and_expansion`: `body == "not_served_in_slice"`, `expand` returned `not_found_or_unauthorized`
     - `test_00_empty_discovery_recovery_and_session_binding`: ok
     - `test_redact_lost_reply_reuses_durable_result`: ok
  2. Standalone token-count and error-format probe via `bash scratch/probes/run_cj -c ...`:
     - `mcp tools(config=1) count=21 tokens=1974`
     - `mcp tools(config=2) count=21 tokens=2000`
     - `mcp procedure tokens= 175`
     - `restore.interval_json` returns `[utc(lower), utc(upper) or None]`, which `errors.refusal` formats cleanly without spaces.
- **Not examined / limits:** Did not run any test suites or modules; did not exercise live PostgreSQL outages, multi-session concurrent barrier/fence races, crash-between-steps fault injections in `purge.py`/`backup.py`/`restore.py`/`logged.py`, `restore_command.py`, `backup_work.py`, `backup_worker.py`, `reconcile.py`, or `upgrade*.py`; did not inspect `tests/reference_chunker.py`, `tests/reference_markdown.py`, or `tests/test_reference_chunker.py`; did not launch any subagents; did not read outside this folder.

---

## Required closing answers

- **Material findings (including from any tools or agents launched):** Nine findings reported above (`F-CJ-01` through `F-CJ-09`), including four `must` findings (`F-CJ-01` to `F-CJ-04`), five `limit` findings (`F-CJ-05` to `F-CJ-09`), one `SERIOUS CHALLENGE` note on D4 §§13.1–13.3 (`F-CJ-05`), and one already-tracked pending implementation item (D-244 point 6(a) in `restore_coverage.py`). No subagents were launched.
- **Realized results / gate evidence and null envelope:** This review ran the 8 single-case witness probes in `scratch/probes/cj_db.py` and one non-DB token/formatting probe on the disposable merged copy; it prepares no gate evidence and accepts no code or text. Null envelope: examined D4 0.86 §§10.5–10.10, 12.2–12.6, 13.1–13.3, 14.1–14.5 (partial), 17–20 and Amendment 1 Draft 6; did **not** examine live multi-session concurrency races, physical backup/replica outages, `restore_command.py`, `upgrade*.py`, `purge.py` lines 251–879, `backup.py` lines 1–2569, `restore.py` lines 1–1964, or any full test suite.
- **More than one variant evaluated:** No. Only the single merged state in this folder was evaluated, with no edits made.
- **Judgment on accepted authority:** Searched `workplans/active/UPMS_Owner_Ratification_*` and `UPMS_D4_0_85_Amendment_25*` for ratified `README.md` readings (`I-70`, `I-124`), `Conformity_CA`–`CI` and `P80`–`P90` for prior findings/repairs, and D4 0.86 / Amendment 1 Draft 6 for internal tensions. Could not reach historical git commits (no `.git` history in this disposable copy), `D1 1.22` / `D2 1.18` / `core 6.35` / `annex 6.33` / `profile 0.61` line-by-line, or any outside records. Found: (a) a real tension inside D4 §§13.1–13.3 vs. R-6 on whether `cancelled`/`fenced` release rights count as exposure (`F-CJ-05`, mirrored by an internal disagreement between `release.releases_covered` and `deletion._status`), (b) `I-124` in `src/upms/README.md` is unratified yet used to justify `body: not_served_in_slice` against D4 §10.8 (`F-CJ-06`), and (c) D-244 point 6(a) is ratified while `restore_coverage.gap_lines` still implements the pre-6(a) wording (already disclosed in D-244 §2).
