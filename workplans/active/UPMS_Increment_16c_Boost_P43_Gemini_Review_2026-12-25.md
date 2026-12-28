# Independent review of piece P43

**Reviewer:** Gemini Helium (outside reviewer)  
**Subject:** `scratch/P43.diff` and `workplans/active/UPMS_Increment_16c_Boost_P43_Report_2026-12-25.md`  
**Governing authority:** D4 0.85 and evidence 1.89 with Amendments 1–10, 12 (D-224) and 13 (D-225). The core's Amendment 1 (D-223) is not in use yet.  
**Verdict: NO-PASS**

Three **must** findings block acceptance: while a local recovery log write is uncertain, a non-logged call can still steal its request identity; three other log-failure paths still miss local `OSError` handling (and `prepare_operation` leaves orphan parts); and `index_reference._surely_absent` disagrees with `analyzer.fragments` and the fallback analyzer on halfwidth katakana, casefolding/ligature expansions and `U+001C–U+001F`, claiming false absence on `ｶﾞ部`.

---

## Findings

### F-GP43-01 — must — High
**Uncertain local log append leaves `pending_position()` returning `None`, allowing another operation to steal the request identity**

- **Where:** `src/upms/recovery_log.py:527-530` (`RecoveryLog.pending_position`), `src/upms/logged.py:502-504` (`LoggedOperations._pending_reference`), `src/upms/logged.py:349-355` (`LoggedOperations.known`), `src/upms/committer.py:778-782` (`Committer._commit`), `src/upms/daemon.py:1026`.
- **What fails:** Amendment 13 Text S (`D4 §6.2`) requires that when admission is uncertain, neither a terminal answer is stored nor new work starts until reconciliation establishes the binding or proves absence. `LoggedOperations.run()` calls `self.log.settle()`, so a logged retry waits properly. A **non-logged** call (such as `capture`) does not enter `_operation_lock()` or call `settle()`. It checks `Committer.pending_request`, which calls `self.log.pending_position(principal, ref.hex())`. That method reads only `self._pending_operations` and ignores `self._uncertain`.
- **Concrete case:** A logged `correction` writes entry 1 completely to disk, then `os.fsync` raises `OSError` and `_reload()`'s `local.sync()` also raises `OSError`. Now `_uncertain` is `True`, `_head` is `0`, and `_pending_operations` is empty. While the disk error persists, a non-logged `capture` with the same principal and `request_id` sees `pending_position(...) is None`, commits, and stores its row under that `request_ref` in `canonical.idempotency`. Likewise, `daemon.py:1026` gets `known(...) == False`. Once `local.sync()` recovers, `settle()` indexes entry 1 with the same `request_ref`.
- **Status:** **Reproduced** the `RecoveryLog` state in a short probe: after `append` wrote entry 1 and raised `OSError` with `sync()` failing, `log._uncertain=True`, `log.head=0`, and `log.pending_position('p1', 'a'*64)=None`; after `settle()`, it returned `1`. The collision with `Committer._commit` is **reasoned** from `committer.py:778-782` and `logged.py:502-504`.
- **Smallest repair:** In `LoggedOperations._pending_reference` (or `RecoveryLog.pending_position`), if `self.log._uncertain` is `True`, raise `UpmsError("recovery_log_unavailable", pending=True)` without doing disk I/O under the commit lock.

---

### F-GP43-02 — must — Medium
**Local log `OSError` is still unhandled in `_stored`, `_after_commit` and `prepare_operation`**

- **Where:**
  - `src/upms/logged.py:495-499` (`_stored`: `self.log.flush_pending(through=decision.position)` catches `rl.CopyUnavailable` only).
  - `src/upms/logged.py:569-572` (`_after_commit`: `handler.after_commit(...)` catches `rl.CopyUnavailable` only, although `src/upms/restore.py:1422` calls `ops.log.append({"kind": "disposition", ...})` inside `after_commit`).
  - `src/upms/recovery_log.py:648-653` (`prepare_operation`: catches `CopyUnavailable` only, not `OSError`).
- **What fails:** In `_stored` and `_after_commit`, a local `OSError` leaks as an internal error instead of `recovery_log_unavailable{pending=True}` (as Text S / `D4 §6.2` requires). In `prepare_operation`, when `self.append` for an `operation_part` raises `OSError` after writing bytes, `self._attempts[reference]` is not saved; after `settle()` succeeds, the retry writes a duplicate set of `operation_part` entries (and for a staged replacement or redaction, runs `prepare`/`stage` again with new IDs). `_uncertain` *is* set by `RecoveryLog.append`, so no duplicate `OPERATION_KIND` entry is executed, only orphan parts and an untyped error.
- **Concrete case:** A large `correction` calls `prepare_operation`. Part 0 is written to disk and `fsync` raises `OSError`, while `sync()` also fails. `retry_operation` returns `None`. After `settle()` and retry, the local log holds 3 `operation_part` entries while the manifest uses `[3, 4]`.
- **Status:** **Reproduced** for `prepare_operation` in a short probe (3 part entries written, manifest `[3, 4]`). **Reasoned** for `_stored` and `_after_commit`.
- **Smallest repair:** Wrap `flush_pending` in `_stored` and `handler.after_commit` in `_after_commit` with `self._log_answers(request_id=request_id)`. In `prepare_operation`, catch `(CopyUnavailable, OSError)` so previously recorded `positions` are preserved (and if the failing part may have landed, recover or note that an unrecorded part can still orphan one `operation_part`).

---

### F-GP43-03 — must — Medium
**`index_reference._surely_absent` disagrees with `analyzer.fragments` and the fallback analyzer, claiming false absence on `ｶﾞ部`**

- **Where:** `src/upms/index_reference.py:49-60` (`_surely_absent`), compared with `src/upms/analyzer.py:32, 281-289` (`_OUTER`, `fragments`) and `src/upms/index_reference.py:67-71`.
- **What fails:** `analyzer.fragments` runs `normalize(text)[0]` (NFC, casefold, `U+FF01–U+FF5E` to ASCII, `U+3000` to space, `U+FF66–U+FF9F` via NFKC, NFC, casefold) and trims `[\p{P}\p{White_Space}]`. `index_reference._surely_absent` runs only `unicodedata.normalize("NFC", text)` and trims `str.isspace()` or category `P*`.
- **Concrete cases (all reproduced):**
  - Halfwidth katakana + voiced mark: on a corrected `Hant` span `"ガ部署"`, query `'\uff76\uff9e部'` (`ｶﾞ部`) or `'\uff76\u3099部'`. `analyzer.normalize` turns it into `'ガ部'` (length 2, **zero** trigrams), so `index.py` correctly reports it as a fragment (`Hant`). `_surely_absent` sees length 3 and returns `True` (claims absence).
  - Casefold / ligature expansion: on `"ss部署"`, query `'ß部'` (also `'ﬁ部'`, `'ﬂ部'`, `'İ部'`, `'ß部。'`). `analyzer.normalize` turns `'ß部'` into `'ss部'` (length 3, trigram `'ss部'` matches `'ss部署'`), so `index.py` treats it as sure. `_surely_absent` sees length 2 and returns `False` (claims unknown).
  - Control separators `U+001C`–`U+001F`: `str.isspace()` is `True`, while `\p{White_Space}` is `False`. On `'\x1c部署'` and `'部署\x1f'`, `_surely_absent` strips them (`zh` sure, `Hant` open), while `analyzer.fragments` keeps them (`zh` open, `Hant` sure).
- **Status:** **Reproduced** in a short probe (10 disagreements across those inputs; verified `doc='ガ部署'`, `q='ｶﾞ部'` gives `q_tri=[]`, `match=False`, and `doc='ss部署'`, `q='ß部'` gives `q_tri=['ss部']`, `match=True`).
- **Smallest repair:** Apply the same width/NFKC/casefold normalization already implemented at `index_reference.py:67-71` in `_surely_absent` before trimming, and trim with `\p{White_Space}` (instead of `str.isspace()`).

---

### F-GP43-04 — limit — Medium
**A redacted copy of a corrected `Hant` span drops `language_corrected`, allowing false absence on 3-character atoms with outer punctuation**

- **Where:** `src/upms/lifecycle.py:622-635` (`_copy_spans`) and `src/upms/lexical.py:143-148` (`Span.kind`).
- **What fails:** The report mentions that a redacted copy loses the correction mark. The concrete consequence is worse than falling back to the old rule: for a two-Han atom (`部署`), `applicable_rules` excludes `fallback` so the span stays `atom_not_representable`. For a **3+ character atom with outer punctuation or spaces** such as `"部署。"` or `" 部署 "`, `applicable_rules` *includes* `fallback`. Because `language_corrected` defaults to `false` on the copy, `Span.kind` returns `None`, so `index.py` treats `"部署。"` as evaluated and reports **false absence** (and `NOT 部署。` reports a **false hit**) on a surviving copy containing `"部署"`.
- **Status:** **Reasoned** from `lifecycle.py:622-635` and `lexical.py:143-148`.
- **Smallest repair:** Include `language_corrected` in the `SELECT` and inserted row dict in `_copy_spans`.

---

### F-GP43-05 — limit — Low
**Evidence items not exercised beyond those listed in report section 6**

- **Where:** `workplans/active/UPMS_Increment_16c_Boost_P43_Report_2026-12-25.md` section 6, against Amendments 12 and 13 and the test diffs in `scratch/P43.diff`.
- **Items not listed in the report's open list:**
  - **W-58:** (1) resuming an earlier job carrying a different label or generation for a bare-`zh` / `Hani` correction; (2) the fully evaluated empty-scope absence control in Search; (3) W-58 Search runs `"成，"` and `"部"`, omitting `"成，然后"` (`tests/test_increment16c8a_db.py:723`); (4) the postings-skip check (`tests/test_increment16c8a_db.py:739-742`) covers only `lexical.Phrase("部署。")`, without repeating `NOT 部署` or `OR`, and without asserting `pruned_segments` vs postings scan; (5) W-58 Restore also requires a separate missing-payload warning on the restored cut without its payload (report mentions missing restore without text, not that warning); (6) the mixed-evidence fixture `'络續部署'` asserts only the output `'Hani'`, not that both script evidences are present.
  - **RL-1 (i)** (`tests/test_logged.py:244-287`): does not test a torn (partial) local frame during `append`, a restart after an uncertain local append (`RecoveryLog.__init__` / `reconcile`), a non-logged call sharing `request_id` while `_uncertain` is `True` (F-GP43-01), a multi-part operation failing locally with `OSError` (F-GP43-02), or a `disposition` append failure (`restore.py:1422`).
  - **X22** (`tests/test_logged.py:329-334`): exercises `LoggedOperations` directly without fences or release checks, whereas the amended row specifies *"once applicable fences clear and current release checks pass"*.
  - **T02 (b)** (`tests/test_lifecycle.py:700-725`): checks outcome, `result_id` and `request_ref` join, without explicitly checking unchanged `request_digest`.
- **Status:** **Reasoned** from comparing the amendment rows with the diffs.
- **Smallest repair:** Add those assertions/cases or list them explicitly in the open-evidence summary.

---

### F-GP43-06 — limit — Low
**Pre-existing: a dictionary-pruned segment turned into `atom_not_representable` is skipped during a later `pruning_incident` rescan**

- **Where:** `src/upms/index.py:842-853`.
- **What fails:** When `select_candidates` returns `Part("pruned", ...)` and `with_coverage` replaces it with `Part("unevaluated", ..., "atom_not_representable")` because of an open span, `if part.status == "pruned":` at line 843 is `False`. If a later segment triggers `out.pruning_incident = True`, the earlier segment is not in `previously_pruned` and is not rescanned. This is pre-existing for T60 spans, and P43 routes open Chinese-fragment segments through the same path.
- **Status:** **Reasoned** from `index.py:776-780, 818-853`.
- **Smallest repair:** Track `if part.status == "pruned":` before `with_coverage` rewrites the part (or remember dictionary-pruned segments separately).

---

## Answers to the brief's six questions

1. **Compliance across all paths.** On `index.py` (delta, postings, negation, dictionary prune, renderings), `e2.py` (`settle(unknown)`), `search.py` (`fragment_note` in JSON and text, hidden-note exclusion), `lifecycle.py` (bare-`zh` script selection, saved `Hans`/`Hant` retention, admission before reading, `payload_unavailable{kms}` / `{payload_io}` before logging, `LeaseEnded` -> `payload_io`, containment without processors, replay from logged script and older entries without script), the implementation follows Amendments 12 and 13 except for:
   - `F-GP43-01` and `F-GP43-02` on uncertain/failing local recovery log writes;
   - `F-GP43-03` on `index_reference._surely_absent`;
   - `F-GP43-04` on redacted copies of corrected `Hant` spans.
   - Merged and rebuilt parts inherit `language_corrected` dynamically because `lexical.spans(..., confidence=True)` reads it from `canonical.span`; the worker's `confidence=False` path does not need it.
   - On serving routes: `search.py` emits `fragment_note` in both JSON and text; `overview.py` (`get_context`) passes through `skipped` reasons from `search.context_hits` without `fragment_note` (already noted in the report as P44 work); coordination records are not spans and are outside Amendment 12 Text 1.
   - No `SERIOUS CHALLENGE` to the ratified texts.
2. **False absence, lost confirmed hit, or false "not evaluated".** No false absence, lost confirmed hit, or false "not evaluated" was found in `index.py` or `e2.py` on unredacted canonical spans. The two real exceptions are `F-GP43-03` (false absence in the reference oracle on `ｶﾞ部`, and false unknown on `ß部` etc.) and `F-GP43-04` (false absence for `"部署。"` / `" 部署 "` and false hit for `"NOT 部署。"` on a redacted copy of a corrected `Hant` span).
3. **Repaired recovery log fault across all operations and restart.** Across a **restart**, `reconcile` + `RecoveryLog.__init__` sync and re-index the authenticated prefix on disk, so restart handles an uncertain local append correctly. Within the **same process**, `LoggedOperations.run()` calls `settle()` before admission, so logged retries wait until `local.sync()` succeeds. It does **not** hold for non-logged calls sharing a `request_id` while `_uncertain` is `True` (`F-GP43-01`), and `_stored`, `_after_commit` and `prepare_operation` still miss local `OSError` (`F-GP43-02`).
4. **Is there a clearly smaller way for the 131 product lines?** In `scratch/P43.diff`, product additions outside `index_reference.py` and `README.md` are: `analyzer.py` +12, `lexical.py` +15/-2, `index.py` +81/-16, `e2.py` +2, `search.py` +17/-1, `lang.py` +4 (131 added total, 112 net). There is no dead code or obvious large rewrite. Merging `index._exact` and `index._open` into a single `(bool | None, ranges)` evaluator would shave roughly 10–15 lines and avoid evaluating a non-matching fragment span twice inside `confirm`, at the cost of touching non-fragment `_span_exact` callers. Everything else (`fragment_spans`, `settle`, `Span.kind`, `FRAGMENT_NOTE`) earns its place.
5. **RETRY-1 (e) and `preview_changed`.** Text S allows `preview_changed`: RETRY-1 (e) says only *"Require refusal without disclosure and no replacement result"* and names no error code. From the error code alone, a caller **cannot** tell whether a stored result exists: a fresh `delete_confirm` (no stored result) with a valid confirmation token and write rights withdrawn hits `deletion._fresh` (`src/upms/deletion.py:678-685`), which converts `forbidden` to `None`, so `Operation.prepare` (`src/upms/deletion.py:751-753`) raises `preview_changed` with no `fresh_preview`, and `daemon.py:1493` returns `{"error": "preview_changed"}` with no result, content or token — the same shape as `preview_page` (`src/upms/deletion.py:451-458`). Two pre-existing caveats: (a) the fresh attempt *stores* a void `preview_changed` result, burning that `request_id` even if write rights return; (b) changing only `preview_page` to `forbidden` would create a stored-vs-fresh oracle unless `Operation.prepare`/`_fresh` also refuses with `forbidden` before storing. Also note that `Operation.authorize` (`src/upms/deletion.py:714-718`) is a no-op for `deletion_barrier` and `deletion_schedule` (only `preview_page` checks write rights on the voided-preview branch), and `historical=True` (`src/upms/deletion.py:461-464`) checks read rights only.
6. **Completeness of the report's unbuilt list.** No — see `F-GP43-05` for the additional gaps in W-58, RL-1 (i), X22 and T02 (b).

---

## Files read, commands run, and what was not examined

- **Read:** `workplans/active/UPMS_Increment_16c_Boost_P43_Report_2026-12-25.md`, `scratch/P43.diff` (full, 1461 lines), `workplans/active/UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`, `workplans/active/UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md`, `workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md`, `workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md`, `src/upms/analyzer.py`, `src/upms/lexical.py`, `src/upms/index.py`, `src/upms/index_reference.py`, `src/upms/e2.py` (300–425), `src/upms/lifecycle.py` (135–450, 590–674), `src/upms/lang.py` (140–200), `src/upms/logged.py` (170–360, 410–690), `src/upms/recovery_log.py` (1–120, 160–245, 250–355, 350–691), `src/upms/committer.py` (1–250, 740–834), `src/upms/daemon.py` (1410–1525), `src/upms/deletion.py` (105–170, 250–400, 400–500, 540–698, 700–830), `src/upms/search.py` (635–710, 1110–1165, 1330–1430, 2520–2665, 3110–3320), `src/upms/index_jobs.py` (115–190, 340–395), `src/upms/overview.py` (595–640), `src/upms/restore.py` (1410–1440), `src/upms/backup.py` (1610–1635), `tests/test_increment16c6c_db.py` (295–320, 2780–2855), plus targeted `grep` lookups in `src/upms/` and `tests/`.
- **Ran:**
  - Read-only `ls`, `wc -l`, `grep` commands.
  - One diff-stat and normalization probe (pure Python + `regex`; `Stemmer` and `lingua-language-detector` metadata are not installed in the system `python3`, so full `index_reference` import failed and `lang` import failed at `importlib.metadata`).
  - One `RecoveryLog` probe in a temporary directory reproducing `F-GP43-01` and `F-GP43-02` (`prepare_operation`).
- **Not examined:** No PostgreSQL tests, no test modules or suites, no Unix-socket tests, no mutant runs, and no full read of D1 1.22, D2 1.18, D4 0.85, evidence 1.89, or unrelated modules.

---

## Required closing answers

- **Material findings:** `F-GP43-01` (must, High), `F-GP43-02` (must, Medium), `F-GP43-03` (must, Medium), `F-GP43-04` (limit, Medium), `F-GP43-05` (limit, Low), `F-GP43-06` (limit, Low). No other agents were launched.
- **Realized results / gate evidence:** No realized product results or gate evidence were produced, run or prepared. The review examined `scratch/P43.diff`, the P43 report, the cited code paths and two small isolated probes (diff stats + Unicode normalization/fragment probe, and `RecoveryLog` uncertain-append/multipart `OSError` probe); it did not run PostgreSQL, full tests, Unix-socket tests or mutants.
- **Multiple variants evaluated:** None (no edits or variant runs were made).
- **Accepted authority tensions:** I checked Amendments 12 and 13, their ratification records, `P43.diff`, and the cited code paths and comments for recorded tensions. I could not reach full D1 1.22 or D2 1.18 text searches in this brief review. I found no tension in the ratified texts of Amendments 12 and 13.
