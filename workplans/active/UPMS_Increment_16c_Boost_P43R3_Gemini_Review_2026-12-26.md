# Outside review of piece P43R3 (Chinese search, and the log's answers after a fault)

**Verdict: NO-PASS.** SSDP 7.2.1. Reviewer: Gemini Helium (outside reviewer); Claude authored the code and tests. Reviewed against D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 (D-224), 13 (D-225), and 14 (D-226; `scratch/UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md`). Amendments 15 to 17, 19 and 20 were not checked for this piece beyond the F93 merge surface.

The core P43R3 repairs for F-B40-01, -03, -04, -05, -06, -07 and -09 are sound. Two **must** findings remain around `_log_answers`: four broad wrappers swallow non-log `OSError` faults (breaking P47D's `F-RP47B-04` separation and turning store/KMS/payload I/O faults into `recovery_log_unavailable`), and several direct log reads remain unwrapped once those broad wrappers are narrowed (two already leak without them).

---

## 1. Status of findings F-B40-01 to -09

| Finding | Status | Basis |
| --- | --- | --- |
| F-B40-01 | **Repaired** | `capture._capture` (`src/upms/capture.py:631-632`) calls `committer.require_free(principal, request_id)` when `not prior`, before `checkpoint_args`, `edit.authorize`, `_quota`, `disk.require`, manifest recording and `spans_for`. `coordination._prepare_offer` (`src/upms/coordination.py:536`) calls `committer.require_free` right before `embedding.request_vector`. `Committer.require_free` (`src/upms/committer.py:771-776`) settles via `_settled` and raises `idempotency_conflict`; `_commit` checks again under `_commit_lock`. |
| F-B40-02 | **Still a must** | Dropping `recovery_log.answers` and keeping `_reload()` inside `append()` are **rightly dropped** under Amendment 14 (the `pending`/`request_id` pair is emitted only when an authorized, authenticated matching entry is waiting for its decision). `RecoveryLog._reload()` keeps a complete damaged frame reserved (reproduced), `reconcile(known=self._head)` refuses to drop unseen entries (reproduced), `_settle` sits inside `_operation_lock`'s `try` block, and `known`/`resolve_unresolved` hold `_operation_lock`. **However**, four broad `_log_answers()` wrappers hide non-log `OSError` faults (**F-GP43R3-01**) and unwrapped log reads still leak (**F-GP43R3-02**). |
| F-B40-03 | **Repaired** | `RecoveryLog.retry_operation` (`src/upms/recovery_log.py:661-666`) discards a missing/mismatched last provisional position and clears an empty attempt **before** comparing `body["request_binding"] != binding` (reproduced). |
| F-B40-04 | **Repaired** | `lexical.CORRECTED` (`src/upms/lexical.py:179-188`) dynamically walks `canonical.ancestry_edge` (`redaction_of`) and `canonical.span` origins to `canonical.control.language_tag` (`commit_position < s.commit_position`), treating a deleted intermediate span row (`o.span IS NULL`) conservatively as corrected. `index_jobs.source_span` (`src/upms/index_jobs.py:326-332`) also reads `CORRECTED`, covering renderings of unmarked copies and archives after restore. |
| F-B40-05 | **Repaired** | `index._truth` (`src/upms/index.py:375-394`) computes truth and confirmed byte ranges in one three-valued walk, keeping ranges only where `value` is `True`. On `完成，然后部署`, `(完成 AND NOT 部) OR 然后部署` returns `(True, ((9, 21),))`. Rendering-source comparison (`src/upms/index.py:671`) uses `_truth` too. |
| F-B40-06 | **Repaired** (with minor limits) | `analyzer.core`, `lexical.Atom.bare` / `Atom.on`, `index._truth`, `index._applicable_rules`, dictionary pruning (`src/upms/index.py:755-756`), posting checks (`src/upms/index.py:779`) and `index_reference._without_outer` / `bare` (`src/upms/index_reference.py:49-53, 206-217`) all strip outer punctuation and spaces for corrected `Hant` spans. See **F-GP43R3-04** for Unicode 14+ punctuation drift in the oracle. |
| F-B40-07 | **Repaired** | `LoggedOperations._to_publish` (`src/upms/logged.py:712, 733, 741-745`) records replacement publication debt before `_decide`, both after `commit_bound` and when `_resolve` finds an existing committed row. After a crash, `recover_payloads()` runs at startup (ordinary mode, `src/upms/daemon.py:397`) and after `logged.retry_replica()` finishes (replica mode, `src/upms/daemon.py:467-469`), scanning `mirror.live_references`. |
| F-B40-08 | **Limit (still open)** | P43R3 adds `test_RL1_d_j_…` and four `test_W58_*` tests. X22 with fences/release checks, X10 V4, W-58's resumed job after worker exit and missing-payload restore warning, and Unix-socket runs/mutants remain open (as report §3 notes). Note: `src/upms/overview.py:1052-1053` already appends `fragment_note` to `get_context` text when `retrieval_coverage` carries it (`src/upms/search.py:2671-2672`). |
| F-B40-09 | **Repaired** | The duplicate `_open`-then-`_exact` walk is removed and replaced by `index._truth`, also used by `search._coordination_match` (`src/upms/search.py:1139`). |

---

## 2. Findings

### F-GP43R3-01 — must — Medium
**Four `_log_answers()` wrappers convert non-log `OSError` faults into `recovery_log_unavailable`, hiding other faults and reversing P47D's `F-RP47B-04` boundary**

- **Where:**
  - `src/upms/logged.py:379` (`@_log_answers()` on `LoggedOperations._settle_cancellation`)
  - `src/upms/restore.py:1079` (`@LoggedOperations._log_answers()` on `replay`)
  - `src/upms/restore.py:1498` (`with ops._log_answers(), ops.resolution_lock:` in `resolve`)
  - `src/upms/daemon.py:1163` (`with inst.logged._log_answers(): inst.retry_replica()` in `op_backup_config_set`)
- **What fails:** `_log_answers()` catches `(rl.CopyUnavailable, OSError)` and raises bare `UpmsError("recovery_log_unavailable") from None` (`src/upms/logged.py:216-222`). In these four places it surrounds work outside the recovery log:
  1. `_settle_cancellation` calls `self._resolve_before(position + 1, barrier=barrier)` (`src/upms/logged.py:391`), which executes pending handlers (`apply_live`), staging/object-store I/O, DB reads and deletion checks. An `OSError` from a correction payload or object store becomes `recovery_log_unavailable`, reversing P47D's `F-RP47B-04` rule (`tests/test_p47.py:246-256`).
  2. `restore.replay` wraps the entire replay loop, including `handler.apply_decided`, `open_outcome` and DB reads. Any non-log `OSError` turns into `recovery_log_unavailable`, which `src/upms/daemon.py:322-327` treats as a log outage and pauses the restore (`restore_replay_pending`).
  3. `restore.resolve` wraps all of `_resolve_serialized`, including `ops.run`, `_deliver_reissue`, `deletion.preview`, `_reissue` and `_finish_reissue`. A payload/store/KMS `OSError` during reissue is misreported as a log outage.
  4. `op_backup_config_set` wraps all of `inst.retry_replica()`, which runs `replica.enable(self.committer.kms)`, `complete_key_destructions()`, `recover_payloads()`, `mirror.current()`, and `_resolve_before` -> `handler.apply_live`. A KMS/store/mirror `OSError` is misreported to the owner as `recovery_log_unavailable`.
- **Concrete case:** A deletion barrier calls `_settle_cancellation`; an earlier pending correction ahead of a pending cancellation hits `OSError("fixture payload disk")` while reading or writing its payload. Instead of surfacing the payload I/O fault (as P47D requires), the caller receives `{"error": "recovery_log_unavailable"}`. Similarly, a store `OSError` inside `recover_payloads()` during a disable in `op_backup_config_set` returns `recovery_log_unavailable`.
- **Status:** **Reasoned** from the merged F93 source lines cited above (and report §1 explicitly flags these four wrappers for review).
- **Smallest repair:** Remove the four broad wrappers and wrap only the actual log calls listed in **F-GP43R3-02**. (Leave `logged.py:760` in `_reissued` as is — it wraps only `self.log.entry(...)`.)

---

### F-GP43R3-02 — must — Medium
**Direct recovery-log reads/flushes without `_log_answers()` still leak raw `OSError` (or `CopyUnavailable`)**

- **Where:**
  - Already exposed today (not covered by any wrapper):
    - `src/upms/daemon.py:954` (`op_restore_resolve` target listing: `inst.logged.log.entry(position)`)
    - `src/upms/restore.py:1385` (`RestoreResolution._old`, called from `prepare` at `src/upms/logged.py:315`: `self.ops.log.entry(position)`)
  - Exposed as soon as the four broad wrappers in F-GP43R3-01 are narrowed:
    - `src/upms/logged.py:156` (`reload_restore_state`: `self.log.entries()`)
    - `src/upms/logged.py:383` (`_settle_cancellation`: `self.log.flush_pending()`; line 385 already wraps `self.log.entry`)
    - `src/upms/logged.py:574, 580, 584` (`retry_replica`: `reconcile_offsite`, `flush_pending`, `reconcile_offsite`)
    - `src/upms/logged.py:600` (`_resolve_live`: `self.log.entry(position)`)
    - `src/upms/logged.py:616` (`_finish_pending_disable`: `self.log.entries()`)
    - `src/upms/logged.py:908, 918` (`resolve_unresolved`: `self.log.flush_pending()`; `complete_implied`: `self.log.entries()`)
    - `src/upms/restore.py:1108` (`replay`: `log.flush_pending(through=recovered.position)`; line 1083 already wraps `log.entries()`)
    - `src/upms/restore.py:1510, 1516, 1518` (`_resolve_serialized`: `ops._pending_for(binding)`, `ops.log.flush_pending`, `ops.log.entry`)
    - `src/upms/restore.py:1545, 1547, 1551, 1576` (`_deliver_reissue`: `ops.log.entry`, `ops.log.entry`, `ops.log.entries`, `ops.log.flush_pending`)
- **Concrete case:** With a read error (`OSError(5, "read failed")`) on the local log file, calling `op_restore_resolve` with only `position` (target listing) raises an unhandled `OSError` past `daemon.py:812` (which catches only `LogError` and `CopyUnavailable`). Calling `RestoreResolution.prepare` with a failing `self.ops.log.entry(position)` likewise leaks `OSError`/`CopyUnavailable` out of `logged.py:315`.
- **Status:** **Reasoned** by tracing all `.log.` call sites across `src/upms/logged.py`, `src/upms/restore.py` and `src/upms/daemon.py`.
- **Smallest repair:** Wrap each listed log call directly in `with self._log_answers():` / `with ops._log_answers():` (keeping `logged.py:216` unchanged). Note that `logged.py:156` (`reload_restore_state`), `logged.py:574-616` (`retry_replica`) and `logged.py:908, 918` (`resolve_unresolved` / `complete_implied`) are called from both client requests and startup/background loops; `daemon.py:389` and `daemon.py:2657` already handle `UpmsError("recovery_log_unavailable")`.

---

### F-GP43R3-03 — limit — Medium (SERIOUS CHALLENGE to Amendment 13 Text 4 / D4 §12.3)
**`FRAGMENT_NOTE` gives a wrong hint for corrected Traditional Chinese (`Hant`) spans and no hint for short non-Han fallback queries**

- **Where:** `src/upms/search.py:3236-3237` (`FRAGMENT_NOTE`), `src/upms/search.py:2671-2672, 3213, 3318`, `src/upms/overview.py:1052-1053`; Amendment 12 Text 1 (D4 §9.1) and Amendment 13 Text 4 (D4 §12.3).
- **What fails:** `FRAGMENT_NOTE` reads: `"Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one passage."`
  - For `zh-Hans` / `zh` (`Hani`) spans, this is **right** (2+ consecutive Han chars are always indexed).
  - For **corrected `Hant`** spans, a 2-character Han query such as `"部署"` **is already** two consecutive Chinese characters, yet `analyzer.fragments("部署")` includes `"Hant"` (`len(bare) > 2` is required), leaving the span undecided and emitting `FRAGMENT_NOTE`. Following the hint fails again; three characters are needed on the fallback trigram rule.
  - For **uncorrected `zh-Hant`**, Japanese kana, and Korean Hangul, short 1–2 char atoms fall under T60 `atom_not_representable` (not `fragment_spans`) and receive no hint at all. Latin/Cyrillic/Greek/English words need no fragment hint.
- **SERIOUS CHALLENGE:** Amendment 12 Text 1 prescribes the exact two-character hint string for `zh` spans, and Amendment 13 Text 4 extends the fragment-unknown rule to corrected `Hant` spans requiring three characters without supplying a `Hant` hint. Route to D4 (and D4 owner) to define a truthful hint when a corrected `Hant` span is left undecided (for example, naming three characters for traditional-script spans).
- **Status:** **Reasoned** from `analyzer.py:286-294`, `search.py:3236`, Amendment 12 Text 1 and Amendment 13 Text 4.
- **Smallest repair:** Ratify the wording in D4 §12.3, then either emit a `Hant`-specific note when `"Hant"` is among the undecided fragment kinds or adjust `FRAGMENT_NOTE` to state both rules (two consecutive Han characters for simplified/shared spans, three characters for traditional spans).

---

### F-GP43R3-04 — limit — Low
**`index_reference._without_outer` disagrees with `analyzer._OUTER` on 62 Unicode 14–16 punctuation characters**

- **Where:** `src/upms/index_reference.py:52` vs `src/upms/analyzer.py:32`.
- **What fails:** `analyzer._OUTER` uses `regex` (`[\p{P}\p{White_Space}]`), while `index_reference._without_outer` uses Python stdlib `unicodedata` 13.0.0 (`uc.category(c)[0] in "PZ" or c in "\t\n\v\f\r\x85"`). Across Unicode scalar values, 62 code points classified as punctuation by `regex` are `'Cn'` in `unicodedata` 13.0.0 (e.g. `U+061D`, `U+1B4E`–`U+1B4F`, `U+1B7D`–`U+1B7F`, `U+2E53`–`U+2E63`, `U+10D6E`, `U+10ED0`, `U+10F86`–`U+10F89`, `U+113D4`–`U+113D8`, `U+116B9`, `U+11B00`–`U+11B09`, `U+11BE1`, `U+11F43`–`U+11F4F`, `U+12FF1`–`U+12FF2`, `U+16D6D`–`U+16D6F`, `U+1E5FF`). None are common CJK punctuation. By contrast, `\p{Han}` and `\p{sc=Han}` have 0 differences across all scalar values.
- **Concrete case:** On `'\u2e53部署'`, `analyzer.core` yields `'部署'` (`zh` sure, `Hant` open), whereas `index_reference._without_outer` keeps `'\u2e53部署'` (`zh` open, `Hant` sure).
- **Status:** **Reproduced** in a pure-Python Unicode scan probe.
- **Smallest repair:** Replace the `uc.category` test in `index_reference._without_outer` with `regex.compile(r"[\p{P}\p{White_Space}]")` (the module already imports `regex`).

---

### F-GP43R3-05 — limit — Low
**Minor residual edges and open evidence items**

- `src/upms/daemon.py:812-815`: On an ordinary (not restored) instance, `LogError` (such as `invalid_chain` after a complete damaged frame) is re-raised untyped instead of returned as a typed refusal. (Disclosed in report §3.)
- `src/upms/recovery_log.py:487-492`: `reconcile_offsite` passes `known=self._head`. If called *directly* while `_uncertain` holds a complete damaged frame at `self._head + 1` and `offsite` has `self._head`, `reconcile` would discard that frame and `_reload()` would clear `_uncertain`. This is **not** reachable through `LoggedOperations`, because `_operation_lock` runs `_reload()` first and refuses before calling `reconcile_offsite`.
- `src/upms/committer.py:768`: `_settled` invokes `self.settle_log` outside `LoggedOperations._operation_lock`, so a `PositionConflict` there would bypass setting `replica.log_conflicted = replica.startup_replay = True`. Currently latent because `RecoveryLog._reload()` raises `LogError`, not `PositionConflict`.
- `src/upms/lexical.py:186`: `CORRECTED` compares `c.commit_position < s.commit_position` rather than each intermediate copy's `commit_position`. If `copy1` preceded the correction and `copy2` followed it, `copy2` is conservatively treated as corrected (never causes false absence, only possible unnecessary `unknown`).
- `src/upms/index.py:334-341`: `positive_atoms` reads `node.paths` only (not `node.bare.paths`), affecting only BM25 ranking scores when outer punctuation wraps a query matching a corrected `Hant` span via `bare`.
- Open evidence from F-B40-08 and report §3 (Unix-socket tests and mutants, X22 with fences/release checks, X10 V4, W-58 resumed job after worker exit and missing-payload restore warning).

---

## 3. Answers to the brief's six questions

1. **F-B40-01 to -09:** See table in §1. Repaired: -01, -03, -04, -05, -06, -07, -09. Rightly dropped parts of -02: `recovery_log.answers` and skipping `_reload()` on failed `append()`. Still a must: -02 (see F-GP43R3-01 and F-GP43R3-02). Still an open limit: -08.
2. **Chinese index:** Traditional and simplified forms, mixed text, single characters and multi-part texts (`PART = 1 << 18`, with `fallback` peeking two graphemes ahead and `_PART_END` avoiding Han runs) match Amendments 12 and 13, including after correction, redaction (both new marked copies and old unmarked copies via `lexical.CORRECTED`), rendering comparison (`index_jobs.source_span`), and rebuild. Removed texts remain filtered by `SURVIVING`'s `tombstone` check (`src/upms/lexical.py:194-199`). `CORRECTED` checks `canonical.control` without returning or counting any removed origin text or hit. Note F-GP43R3-04 (62 Unicode 14+ punctuation code points in `index_reference`).
3. **Settlement inside conflict check (`logged.py`):** Two concurrent requests **cannot** decide the same entry: every caller of `_resolve` and `_decide` holds `_operation_lock` (`FairLock`), and `log.append` holds `log._lock`. A non-logged caller's `committer._settled()` calls `settle_log` outside `_operation_lock`, which cannot decide an entry (latent `PositionConflict` flag note in F-GP43R3-05). A saved change **cannot** stay stranded in memory after a failed decision write (`_to_publish` runs before `_decide` on both branches of `_resolve`). After a crash, `recover_payloads()` runs at startup in ordinary mode (`src/upms/daemon.py:397`) and once `retry_replica()` finishes in replica mode (`src/upms/daemon.py:467-469`), recovering any missing live object in `mirror.live_references` (or listing it in `repairs`).
4. **`_log_answers`:** **No** — four broad wrappers hide non-log `OSError` faults (F-GP43R3-01), and `daemon.py:954` and `restore.py:1385` (plus the inner log calls in `logged.py` and `restore.py` once narrowed) still leak raw `OSError`/`CopyUnavailable` (F-GP43R3-02).
5. **Too-short hint:** Right for `zh-Hans` / `zh` (`Hani`), **wrong/misleading** for corrected `Hant` (2 consecutive Han chars still fail and emit the 2-char hint; 3 characters are required), and absent for short uncorrected `zh-Hant`, Japanese kana and Korean Hangul (F-GP43R3-03).
6. **Merge into F93 with P47D and P50R:** Comparing report SHA-256 values against this export shows `analyzer.py`, `capture.py`, `committer.py`, `coordination.py`, `index.py`, `index_reference.py`, `lexical.py` and `recovery_log.py` match P43R3 byte-for-byte; `daemon.py`, `index_jobs.py`, `logged.py`, `restore.py`, `search.py` and `README.md` carry P47D/P50R merges. P50R's restore pause is unaffected (`op_backup_config_set` is blocked with `restore_incomplete` while paused). The one merge collision is F-GP43R3-01: P43R3's broad `_log_answers()` wrapper on `_settle_cancellation` (and the three matching wrappers in `restore.py` and `daemon.py`) overrides P47D's `F-RP47B-04` narrowing of non-log `OSError`.

---

## 4. Files read, what I ran, and what I did not examine

- **Read:** `scratch/P43R3.diff` (full), `workplans/active/UPMS_Increment_16c_Boost_P43R3_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P43R_Sol_Review_2026-12-25.md`, `workplans/active/UPMS_Increment_16c_Boost_P43_Gemini_Review_2026-12-25.md`, `workplans/active/UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`, `workplans/active/UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md`, `scratch/UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` (first 46 KB), `workplans/active/UPMS_Increment_16c_Boost_P47D_Report_2026-12-26.md`, `workplans/active/UPMS_Increment_16c_Boost_P50R_Report_2026-12-26.md`, `src/upms/analyzer.py`, `src/upms/lexical.py` (1–300), `src/upms/index.py` (330–470, 580–860), `src/upms/index_reference.py` (1–250), `src/upms/index_jobs.py` (300–330), `src/upms/logged.py` (1–1060), `src/upms/recovery_log.py` (390–730), `src/upms/committer.py` (740–850), `src/upms/capture.py` (540–740), `src/upms/coordination.py` (470–560), `src/upms/daemon.py` (315–410, 455–495, 760–830, 940–990, 1120–1170, 2620–2695), `src/upms/restore.py` (745–780, 1025–1120, 1375–1395, 1430–1600), `src/upms/lifecycle.py` (535–655), `src/upms/search.py` (1120–1160, 1350–1395, 2650–2695, 3200–3250, 3305–3335), `src/upms/overview.py` (1035–1065), plus targeted `grep` lookups in `src/upms/`, `src/upms/db/migrations/` and `tests/test_p47.py`.
- **Ran:** Read-only `ls`/`grep` commands; one SHA-256 comparison against report §4; two pure-Python Unicode parity probes (`regex` vs `unicodedata` 13.0.0); one `RecoveryLog` probe in a temporary directory reproducing damaged complete frame reservation, `reconcile(known=...)`, and empty `retry_operation`.
- **Not examined:** No test modules or suites, no PostgreSQL or Unix-socket runs, no mutant runs, no full read of D1 1.22, D2 1.18, D4 0.85, evidence 1.89, or Amendments 15 to 17, 19 and 20, and no read of the tail of `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md`.

---

## Required closing answers

- **Material findings:** `F-GP43R3-01` (must, Medium), `F-GP43R3-02` (must, Medium), `F-GP43R3-03` (limit, Medium; SERIOUS CHALLENGE to Amendment 13 Text 4 / D4 §12.3), `F-GP43R3-04` (limit, Low), `F-GP43R3-05` (limit, Low). No agents were launched.
- **Realized results / gate evidence:** No product test results or gate evidence were produced, run or prepared. This review ran only a SHA-256 comparison, two Unicode scalar parity probes, and one isolated `RecoveryLog` probe in a temporary directory; PostgreSQL, Unix sockets, full test modules, mutants, and Amendments 15 to 17, 19 and 20 were not run or fully examined.
- **Multiple variants evaluated:** None (no code edits or variant runs were made).
- **Accepted authority tensions:** I checked Amendments 12, 13 and 14 (first 46 KB), the P43R3/P47D/P50R reports, the P43R Sol review, and the cited code paths for recorded tensions. I could not reach full D1 1.22, D2 1.18, D4 0.85, evidence 1.89, or Amendments 15 to 17, 19 and 20. I found one tension: Amendment 12 Text 1 prescribes a two-consecutive-Han-character hint for `zh` spans, while Amendment 13 Text 4 applies the fragment-unknown rule to corrected `Hant` spans requiring three characters without supplying a `Hant` hint (**F-GP43R3-03**).
