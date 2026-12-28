# UPMS increment 16c · Independent W-26 check

27 December 2026 · SSDP 7.2.1 · **PASS for W-26.** The examined Slice 1a-core copy implements the three surfaces
D-123 accepts. The remaining D1 §11 surfaces are absent under the reading below. D-220's referral on marker
terminology remains open. This report closes no evidence case and conveys no owner acceptance.

## D1 §11 inventory

I wrote the inventory before opening the 24 December checklist. The numbering below follows the natural split of
the D1 list, including separate objection coverage forms. In the table, code paths start at `src/upms/` unless
shown otherwise. “Unaccepted” means no owner record admitted the surface into this slice. Earlier design decisions
such as D-42, D-44/D-46, D-63, D-79/D-80, D-87/D-88 and D-94 describe later behavior.

| # | Surface | Owner authority | Current product and result |
| --- | --- | --- | --- |
| 1 | Question pages and understanding section | Unaccepted | **PASS.** Checkpoints carry writer-supplied `open_questions` and the overview displays them (`checkpoint.py:14`, `overview.py:48`). The owner-only outside-copy confirmation asks about a deletion (`deletion.py:1241`, `daemon.py:2595`). Neither builds a question record or a page of positions and support. |
| 2 | Standing report with its basis | Unaccepted | **PASS.** `standing_ref` is null (`reads.py:307`, `search.py:2918`). Decision basis citations are supported, while coordination refuses claims, judgments and objections (`coordination.py:335,747`). |
| 3 | Fact-check results | Unaccepted | **PASS.** Retrieval assessments are empty and support assessed is zero (`search.py:2924,3339`, `reads.py:314,344`). Study judgments grade fixtures (`tools/study/reports.py:133`). |
| 4 | Retraction impact view | Unaccepted | **PASS.** Retraction is a correction mode (`lifecycle.py:233`, `history.py:276)). Evidence lists ancestry (`history.py:400`), deletion preview lists effects (`deletion.py:301,327`), and `impact_pending` is unevaluated (`reads.py:346`). No scientific impact traversal follows a retraction. |
| 5 | Retention recommendation queue | Unaccepted | **PASS.** The record schema reserves `archived` (`db/migrations/0001_canonical.sql:225`), search refuses archive inclusion (`search.py:179`), and backup looks track copy observations (`archive_looks.py:134,281`). No record-level recommendation or decision queue. |
| 6 | Masked review packages and block-and-return | Unaccepted (D-42 places anonymous review in Slice 3) | **PASS.** Blind judging sheets are study tooling (`tools/study/reports.py:13,40`). The coordination blocker is a record kind (`coordination.py:26`). Recovery kits and restore review serve the operator (`daemon.py:2551,2557`). |
| 7a | Decision status and labels for `reported` and `recorded` | D-123 | **PASS.** Built in `coordination.py:351,1299` and `db/migrations/0001_canonical.sql:346`. The projections carry interpretation and evidential-route qualifications as D4 §12.1 specifies. |
| 7b | Both `validated` states, decision signatures and late-objection delta | Explicitly excluded by D-123 | **PASS.** Writes refuse `validated` (`coordination.py:358`), SQL admits only the two accepted statuses, and projections have no signature or delta (`coordination.py:1299`). |
| 8 | Deletion and withdrawal markers | Unaccepted. D-220 refers the reading to D1 | **PASS on the core reading.** Lifecycle status, tombstone and surviving-link labels exist (`history.py:212–224`, `db/migrations/0001_canonical.sql:527`, `checkpoint.py:190`). No attributed substitute record or unresolved-objection projection. See F-SW26-01. |
| 9 | Participant-visible fields of anonymous-review records | Unaccepted | **PASS.** No anonymous review record in the canonical kind inventory (`db/migrations/0001_canonical.sql:209–227`) or operations (`daemon.py:2545–2609`). The coordination `sealed` column holds value or purpose (`0001_canonical.sql:347`). |
| 10 | “Target withdrawn, not re-examined” on markers and question pages | Unaccepted for this slice (D-63 semantics) | **PASS.** Coordination records may close as `withdrawn` (`coordination.py:26–33,821`). No objection state is carried forward into a marker or question page. |
| 11 | Restore coverage line | D-123, with D-163 for the protection statement | **PASS.** Built in `restore_coverage.py:23` and carried by history, search, discover, overview and expand. Status separately exposes the unproven-restore line (`restore.py:1978–1994`). |
| 12 | Objection coverage statement | Unaccepted for this slice (D-80/D-87 semantics) | **PASS.** `objection_coverage` is null (`reads.py:347`, `search.py:3342`). The coordination-status caveat and restore-loss warning concern different states (`coordination.py:29`, `restore.py:104–106`). |
| 13 | Shared-copy objection coverage | Unaccepted for this slice (D-88 semantics) | **PASS.** The store admits only personal scopes (`db/migrations/0001_canonical.sql:163`), with no sharing operation or original-to-copy objection projection (`daemon.py:2545–2609`). |
| 14 | “Cites a withdrawn record” | D-123 (D-83 semantics) | **PASS.** Built from a readable exact basis and readable qualifying author act (`coordination.py:1331–1356`). The same label covers qualifying retractions. |
| 15 | “Resolved by assessment at” target label | Unaccepted for this slice (D-94 semantics) | **PASS.** Coordination actions close coordination records, and objection resolution is reserved in the recovery format (`coordination.py:821`, `recovery_log.py:53–56,176`). No assessment-target projection. |
| 16 | Appointment-refusal warning before anonymous writing | Unaccepted for this slice (D-79 semantics) | **PASS.** No critic appointment or anonymous write entry in `daemon.py:2545–2609`, `mcp.py:89–228` or `cli.py:764–886`. |

## Findings and comparison with the 24 December checklist

- **F-SW26-01 · D1 text owner · F-W26-01 remains referred.** D4 §10.8 requires revision history with deletion
  states. §12.6 and evidence T03(a) require surviving authored records to indicate deleted inputs. History retains
  the revision identity, kind, commit time and permitted deletion state/time, then stops before serving a deleted
  body (`history.py:181–224`). Notes and evidence can indicate a deleted endpoint, and checkpoints and decisions
  qualify surviving references (`history.py:67–73,400–434`, `checkpoint.py:190–205`, `coordination.py:1305–1309`).
  Core §12.3 separately defines a substitute for deleted standing-bearing material with author, curator, date and
  reason, plus the author-withdrawal form with live objections (D1 F-3b). The registry reserves `marker` for later.
  This supports reading D1 §11's shorthand as the accountability surface. D-220 §3 leaves that reading with D1's
  owner. No new exception to D-123 is needed for the D4 diagnostics.
- **F-SW26-02 · D4 evidence and implementation · A reply can bypass both current tests.** The old test in `c3a776c`
  examined 14 exact Python string literals. Its replacement checks MCP names and input schemas, CLI names/options,
  daemon names, migration tokens, enum values and configuration keys
  (`tests/test_increment16c8a.py:96–154,224–270`). Exact inventories cover `upms_` tools and top-level commands. A
  neutral name in a daemon route, nested CLI command or SQL table can escape the word checks. An existing route can
  emit new fields or text without changing the inventories. The DB test checks an exact delta key in recent-event
  overview lines only (`tests/test_increment16c8a_db.py:211`). I added a synthetic late-objection payload named
  `after_review` to full decision history in a disposable copy. Both tests passed. A single exact-key assertion on
  the full-history decision object passed on the baseline and caught it. Put that assertion into an existing
  full-history decision fixture if retaining a guard for this gap. An exact key set catches renamed fields in that
  projection. Keep the checklist for other projections, labels and prose.
- **F-SW26-03 · D3/D4 · Restore wording outside the W-26 absence check.** F-W26-03 correctly identifies the restore
  warning, status line and backup statement as loss disclosures (`restore.py:104–106,1985–1986`, `backup.py:2627`).
  Core §12.7's unproven-restore paragraph specifies loss categories on affected coverage/history lines. D4 §14.4
  step 4 gives a separate interval form for coverage/history, which `restore_coverage.py:23–34` uses without the
  categories. Reconcile that wording at the restore contract. The accepted restore surface exists and does not
  project the D1 objection-coverage statement.

F-W26-02's exact-zero discrepancy is stale. Current expand and search mark `deletion_markers` unevaluated
(`reads.py:341`, `search.py:3332`). Null or empty standing, impact and objection fields are reserved response shape
under core §10.3, annex R4 and D4 §10.5. F-W26-04's description and test name are superseded by the Closure Tests 6
replacement. F-W26-05 was fixed in accepted Amendment 9 A14 and in proposed evidence 1.90 S-8. I checked that the
marked D1 paragraph is byte-identical in versions 1.20–1.22.

## Changes after the checklist

Against `c3a776c`, daemon operations went from 60 to 64. The additions are `index_revoked`, `index_dropped`, and
the two CLI-only outside-copy confirmation operations (P62/P70R, D-233). The 71 core/serving/meta/migration tables
became 73, adding `upms_meta.archive_look` and `canonical.opening` (migrations 0048 and 0049). These are backup
observations and processing state.

I screened 158 dated Boost report files and traced the plausible additions to source. P32–P32R3/P61 adjust
checkpoint and overview reads. P33 and P51–P52 add operator status, backup observations and repair reporting. P64
qualifies an unavailable restore replacement. P68/P68R search coordination and expose limits on conflict
evaluation. P67/P72–P79 change deletion, admission, retry, timing and custody. The D163 documentation piece changes
displayed help and operating instructions. None adds a surface marked in D1 §11. Checklist lines 72 and 76 now miss
the deletion question and backup observations respectively. The replacement test still pins the same 21 MCP tools.
Checklist lines 58–59 give old operation and table counts.

## Basis, realized results and limits

- **Authority read.** D1 1.22 §11/F-3b/F-7a/F-46, D2 1.18 for related coverage tensions, core 6.34 §§6.9, 10.3,
  12.3–12.4, 12.7 and 17.2, anonymous-review annex 6.7, retrieval annex 6.32 R4, and the relevant D4 0.85/evidence
  1.89 clauses, with the ratified changes screened across Amendments 1–23 and 25–28. Checked owner records by
  subject and hash, including D-123, D-163, D-206/D-208 from the local formulation ref and D-209 onward. Read the
  corresponding passages of proposed 0.86/1.90 as comparisons. Read the earlier checklist after the source
  inventory, then Closure Tests 6 and the relevant Boost reports and reviews.
- **Subject.** The delivered files are the subject. The enclosing Git HEAD and local merged ref do not identify
  these bytes. The sorted SHA-256 list in `scratch/w26-source.sha256` binds 617 files with manifest SHA-256
  `fbc009a34ff7e68983ce8342e6b003cd7803e1217a8bdd7e63978e53732b87a4`. The scan covered source, migrations,
  recorded-schema keys, registrations, rendered reply/code strings, installed-package boundaries, operator docs and
  tools. The three excluded reference files were left unread.
- **Material findings and results.** F-SW26-01 through -03 include the material text, code and tool findings. No
  agents. I produced, ran and inspected synthetic engineering results only. Five selected baseline tests passed
  with isolated PostgreSQL. The separate projection control passed. The mutant was caught only by the added
  assertion. Logs under `scratch/logs/`: `w26-unix.txt`, `w26-projection-control.txt`, `w26-projection-mutant.txt`
  and its diff. The initial long socket-path setup failed before four DB test bodies. The short scratch alias let
  all four run on retry.
- **Variants and null envelope.** Two executable variants: delivered baseline and its single-edit history mutant. I
  inspected the older `c3a776c` source for comparison and exercised the same synthetic decision fixture on the
  baseline and mutant. The response checks cover an overview event and a reported decision's full history. Deletion
  and decision baselines were sampled. No realized scientific results, production data, deployed host, full suite,
  or every SQL/catalog or transport path was examined. The restore wording observation is source-based.
- **Recorded D1/D2 tensions.** Searched local owner records, W-22 and its revision, W-26, reviews and semantic
  history for SC-G0-01, F-W26-01, waiting spans, hidden coverage, T148/T167 and paired-study wording. Found D-123's
  bounded resolution of SC-G0-01 and D-220's open F-W26-01 referral. D-209 settles SC-16C8C-01/F-080-01 for waiting
  spans. D-214 addresses F-A4-14 for the covered hidden-count case. F621-01's evidence distinguishes the two
  resource outcomes. D-208 settles SC-D205-R3-01, with F-D207-R3-01 and D1 F-D122-01 retained as wording items.
  Hosted issues and private discussions were outside reach.
