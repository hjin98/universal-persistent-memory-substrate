# UPMS increment 16c, boost piece P5: fixed durations, and the text beside the JSON

24 December 2026. Author: Claude (Opus 5.6). Base: export of commit `d0a90b4`. Method: SSDP 7.2.1 (no version assigned).
The author does not accept this text. It is for an outside reviewer, who reads it with the code.

## 1. Result

- **F-CT5A-01 is repaired.** The stored overview lines now follow the 168 hours of D4 §11.1 with Amendment 6 point 3.
- **F-CT6-01 is repaired.** The text of a key offer names each record's kind and status (TE-02, Amendment 4 point 8).
- **Five smaller faults of the same two shapes are repaired** (section 3).
- **F-W26-02 is not changed.** D4 does not decide it (section 5).
- **More faults of the same shapes are reported, not repaired** (section 6). Most are in code that this piece may not touch.

No contract, schema or migration changed.

## 2. The two findings

**F-CT5A-01.** `_project_events` in `overview.py` used `interval '7 days'` twice. PostgreSQL reckons days in the session's time zone. Across a clock change a week has 167 or 169 hours. The database takes its zone from the host, so this happens in ordinary use, not only in the test. Both places now say `interval '168 hours'`. The overview that a reader is served was right before; only the stored lines were wrong.

**F-CT6-01.** `offer_result` in `coordination.py` gave the revision, author and key in the text, but not kind and status. The JSON had both. The text now gives them.

## 3. Further places repaired

| Place | What was wrong | Text |
| --- | --- | --- |
| `archive_ops.py`, rotation shown and rotation done | "365 days" was added in the session's zone, so it could be an hour off | D4 §22: "Every 365 days" |
| `archive_ops.py`, archive after a purge | "10 min" was added in the session's zone; in the repeated hour of autumn the due time lay 50 minutes before the purge | D4 §14.5: "schedules an archive within 10 min" |
| `coordination.py`, key offer | A similarity check that was not made stood only in the JSON | D4 §10.5: the result carries "in text, every limitation its consequence class requires"; §10.10: a key offer counts as recall |
| `overview.py`, checkpoint in `get_context` | The text lacked author and source classes | D4 §10.5: "states each item's source class and attribution" |
| `overview.py`, hits in `get_context` | The text did not mark a same-key conflict | D4 §12.1 item 4: "shown wherever either record appears" |

The conflict mark in the text is short: `conflicts: 10 (same_key)`. It counts the conflicts that the JSON omits too. It does not name the other records or their authors; the JSON beside it names up to eight. **This is a judgment.** A reviewer may read §11.1 ("as attributed conflicts") as asking for the names in the text as well.

## 4. What is checked

- `test_V3_a_clock_change_…` (held test): put into the tree, then extended. It first covered only a projection that runs after each commit. One new mutant survived that. It now also covers a projection that runs late.
- `test_TE_02_the_text_of_a_key_offer_…` (held test): put into the tree.
- `test_TE_02_a_retried_key_offer_…`: every page's text now needs kind, status and author, at a bound that fits and one token below it.
- `test_T55_R5A01_…`: the text names the check that was not made.
- `test_TE_02_the_text_of_get_context_…` (new): checkpoint author and classes; conflict marks at both layers with ten rivals; no mark on a record without a rival.
- `test_O5_BK5_a_clock_change_…` (new): rotation and archive time across clock changes in both directions.

**Before the repair**, both held tests failed at the intended places: the clock test only at "stored projection", the offer test at "the offer's text names no kind and status".

**Mutants.** 12 new ones with the prefix `p5_`. Each fails at an intended assertion. Five older ones had anchors in lines that changed. They were re-anchored with the same meaning and fail as before.

**Runs.** 34 modules that use the changed code ran in full on the changed product. All tests pass except three that need Unix sockets (section 8). Two points qualify this:

- `test_increment16c8a_db` and `test_increment16c8d_db` first failed at a load near 50 (section 6). Both were repeated as whole modules on the quiet host (load below 13): all tests pass but the one that needs a socket.
- `test_increment16c8c_db` ran in full before its fixture was completed: 29 of 31 passed. After that only its class `ContextShares` was repeated (7 tests, all pass).

The modules: `test_archive_ops`, `test_increment16c8a_db`, `test_coordination`, `test_increment16c8d_db`, `test_overview_replay_db`, `test_overview`, `test_increment11e_db`, `test_increment11c_db`, `test_increment11e_repair_db`, `test_increment11e_repair2_db`, `test_increment11e_repair3_db`, `test_increment10b_db`, `test_increment16c8b_db`, `test_increment16c6a_db`, `test_increment16b_db`, `test_contained_restore_db`, `test_increment16c8a`, `test_increment16c6c`, `test_skeleton`, `test_session_capture`, `test_keys`, `test_increment16c8c_db`, `test_increment16c5_db`, `test_increment16c6c_db`, `test_mutant_launcher`, `test_increment16c7_db`, `test_increment16c8f_db`, `test_deletion`, `test_backup`, `test_gateb_routing`, `test_gateb_integration`, `test_replica`, `test_migrate`, `test_lifecycle`. `--check-anchors`: 2295 definitions, 0 invalid. Logs: `boost/P5` in the shared log folder.

**A fixture was completed.** The first full run showed two errors in `test_increment16c8c_db.ContextShares`. Its hand-made checkpoint had no author, and the text now reads it. The product cannot make such a checkpoint: it takes the line's author from the same document. The fixture got an author. Its page bounds and assertions are unchanged, and the six older mutants that use these two tests (`a2_…`) still fail as intended.

## 5. F-W26-02: `deletion_markers` 0 in `expand`, "not evaluated" in `search`

**Decision: report, no change.** D4 §§10.5 to 10.8 with Amendments 1 to 6 do not name `deletion_markers`. Annex 6.32 R4 lists the field and asks only that a count names its unit and status. D4 §1.2 says that this slice builds no deletion markers. So 0 is true, but nothing counts it. The rule "never stated as zero" in §10.5 is about the waiting numbers only.

The missing sentence could be: *"A quantity of a surface that this slice does not build is reported as not evaluated, never as a count."* Then only `reads.py:324` and reading I-82 in `src/upms/README.md` would change, not `search.py`. The same question holds for `private_source_endpoints`.

## 6. Found, not repaired

**Durations that follow the time zone.** The first four effects were measured on PostgreSQL with zone America/New_York.

| Place | Effect | Text |
| --- | --- | --- |
| `purge.py`, `admission` and `_mark_missed` | The driver sends 24 hours as "1 day". The target became 25 h over the autumn change and 23 h over the spring change | D4 §12.7: "its 24 h live-surface target" |
| `deletion.py:658` | A bulk deletion confirmed in the hour before the autumn change waits 2 h, not 1 h | D4 §12.6: "`execute_at` = confirmation time + 1 h" |
| `search.py:793` | The age of the oldest waiting span was 2 h instead of 3 h | D4 §10.5: "whole seconds from its commit to this evaluation's start" |
| `release.py:184` | In the repeated hour the stored deadline lies 59.5 minutes before the commit. No product code reads it | D4 §5.2 names the field, no value |
| `db/migrations/0040_hub_custody.sql:18` | Replay window of 7 calendar days, by observed time instead of commit time. Migrations are bound by digest; the served overview is unaffected | D4 §11.1 |

**One repair could cover the first four:** set the session's time zone to UTC in `config.core_conninfo`. D4 already says that `committed_at` is UTC. This touches every connection, so it is a proposal and was not tried.

**Texts that say less than their JSON.**

- `deletion.py:418`, preview: the text holds only the notice, not the items, their kinds or the total.
- `deletion.py:1048`, status: the text says only "Deletion ⟨state⟩". D4 §12.6 says that `deletion_status` "carries the line" about copies made outside. The JSON has it.
- Overview lines: the text lacks the key of a coordination record, the time of an event, what a change was, and the count of earlier changes. §11.1 asks for these but does not say "in text". **Question for the owner of D4:** which fields of a hub line must the text repeat?
- Key offers state no source class, in JSON or text. §10.5 asks for it for each item.

**Others.**

- **F-P5-01: `get_context` can leave hub lines out for good.** With 11 commitments on one key, the walk ends with `budget_limited` and `page_over_limits`, no next call, `returned: 0` and `remaining: 11`. The search hits of these records were delivered, but their 11 hub lines never are. The same end came with 9 records and not with 4. The code before this piece does the same. The envelope says so openly, but gives no way to go on. The likely cause is that one line with eight named conflicts is larger than the quarter of a page that hub lines get (`overview.py`, `hub_quota`). That was read from the code, not proven. D4 §11.1 calls the overlay "pageable" and has overflow "paginated".
- **Some overview tests depend on the host's load.** The overview stops its scan after 0.2 s of real time. At a load near 50 on 32 cores the answer was cut, and three tests failed. With a scan that never expires all three pass; with one that always expires all three fail. The helper of the two V-3 tests now fixes that clock. `test_TE_02_kind_status_and_interpretation_…` was left as it is and can still fail on a busy host. Its failure under load ("too many values") was not reproduced exactly by the forced expiry ("not enough values"), so its cause is likely but not proven.
- `src/upms/README.md:401` (I-82) says that `objection_coverage` carries a statement; the code and D4 §10.5 give `null`.

**Checked and right:** the daily archive at 03:00 local (meant so by §14.5), the served overview, replica backup, key expiry in `reconcile.py`, `index.py:483` (it subtracts from a UTC time), and the intervals of seconds in SQL.

## 7. Size of `get_context`

Old and new code, one key, records with long values, all pages walked:

| Case | Old | Names in the text (dropped) | Count in the text (kept) |
| --- | --- | --- | --- |
| 11 records, index | 12 pages, largest 1,474 tokens | 14 pages, 1,494 | 12 pages, 1,476 |
| 11 records, excerpt | 12 pages, largest 1,436 tokens | 14 pages, 1,486 | 12 pages, 1,479 |

The bound is 1,500. Every search hit was delivered in all cases (hub lines: see F-P5-01). The kept form has little room left in the largest page, as the old one had.

## 8. Weak points

- The clock tests use one zone, America/New_York.
- The search for further places was by reading and text search, not by a tool that proves completeness.
- "Text says less than JSON" was compared with real output for the overview, `get_context` and `expand`, and by reading for the others.
- For a time, four test processes ran instead of the allowed three, twice, for one to two minutes. One run of modules was stopped and its remaining modules started again.
- Tests that need Unix sockets cannot run here. In the modules above three stop at the socket: `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`, and in `test_increment16c6c_db.RoundTwoMirror` `test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash` and `test_V29_capture_waits_for_the_real_mirror_stage`. Others are skipped, most of all in `test_replica` (36), `test_increment16c6c_db` (23), `test_increment16c8b_db` (16) and `test_increment16c8f_db` (16). **They must be run outside.**

## 9. The four questions

1. **Findings.** Sections 2, 3, 5 and 6. No other agents were started.
2. **Realized results.** Only test runs and small probes with made-up data; no gate evidence. Examined: time arithmetic and result texts in `src/upms` and its SQL. Not examined: the scripts outside `src/upms`, behaviour on real data, retrieval quality.
3. **Variants.** Three placements of the conflict mark: after the excerpt, named in the header, counted in the header. The first was dropped because memory text could imitate it, the second because of the sizes in section 7. The clock test had two forms; the second came after a mutant survived. Two test set-ups were corrected after errors (a purge needs a surviving record; a wrong field name). One older fixture was completed after two errors (section 4). The first probe of the scan clock did not apply its clock and was repeated. No held-out data was used.
4. **Accepted D1/D2 authority.** Only D1 F-49, as cited in D4 §10.5, for the "not evaluated" line. Searched for "F-49" in the reviews, decisions and readings of `workplans/active` and in `history/`, and read the passages found. Several reviews by Sol discuss how F-49's proportion bears on listing waiting spans (F-46.3); D-209 settled that reading. F-080-04 asked that processing gaps appear in the agent's text, which supports this change. No record was found that speaks against showing a check that was not made. Only the first three mentions in each review were read. Other branches, `workplans/archive/` and the issue tracker were not searched.

## 10. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive_ops.py` | `81395ef12a597d50ec22fde6dcaf1d2aadae18470067c5a84699c67af3bb31e4` |
| `src/upms/coordination.py` | `fa9ef05aecf80ead1c46680adb60fae35090baa539547e6147ddaf071a4c3da0` |
| `src/upms/overview.py` | `56ce6d04b40b3815b2d9dd1d0199ee943d2bfac0c4d0a40c77b11b459bb10d4e` |
| `tests/README.md` | `f319a413a63573b383561fdb4ff1a59af4376932e94d44871c947847c5a3b21c` |
| `tests/review_mutants.py` | `27c7c2667552bb94df01a28aa03cd8638ed0fc24c86e119e9f6e7fe06b66b8f2` |
| `tests/test_archive_ops.py` | `e47c9db037e3d4b7fd58ba89954f184c497a98786db351d8dd27e89479e8dafd` |
| `tests/test_increment10b_db.py` | `ac2438af63e4b344aa025e5c3a8413827707b89629a7f04e1526e0bb8ab7e31d` |
| `tests/test_increment16c8a_db.py` | `d56151a1965736a723a4fb5c0b1e99114b4fcc1c357eb7354820e4356fe33d9c` |
| `tests/test_increment16c8c_db.py` | `5d111d81754ff4aa45bcec358a797d97d4b4b5c1dc9715c7edb97691aa1c5b29` |
| `tests/test_increment16c8d_db.py` | `c8a6af41a2eb6429b0d42dcfc304b19cd7bbcadb34dd49d59652f33f9a3a5a7d` |
