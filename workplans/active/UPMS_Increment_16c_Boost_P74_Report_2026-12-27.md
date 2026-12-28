# P74 · Amendment 28 implementation and evidence

27 December 2026 · SSDP 7.2.1 · Codex author handoff for Claude review

D-240 and D-241 bind Amendment 28 draft 5 at SHA-256 `97e8e293bcf717bb280d2af095322b4f49b23ff08720499cb6a0b8b15987681b`. The starting F155 dispatcher hashes to `841172bdb3ad630c1db2a5750df6cca0f483ffb293bc18766b558d2f91f14767`. The supplied P65 test repair remained in place.

## Findings and changes

- F155 disclosed the copy of an early conflict through restore resolution, left attributable captured input refusals without entries, and could begin newly accounted forms and four logged controls without a sizer. It also sent five results without entries and let a rescan run at the restore gate. The dispatcher now applies authorization and the early refusal rules, checks reply sizing at admission, and records each of the five results before sending it.
- Storage admission could expose its reason to an agent or captured turn before any entry could commit. The reproduction failed for both. Those replies now carry only the accounting failure and identifier. The direct owner's storage admission still gives its own refusal.
- The gate checks a current standby-and-keys observation before reply accounting. The two reauthenticated restore controls can report their durable facts while the restore is closed or gated. A committed disable can clear the gate before delivering its accounted result. Reissue previews follow their release record.
- Removed `_account_owner_refusals`, `_outage_refusal`, the duplicate restore-gate routing and the pre-choice no-entry shortcut. P47's C-13.1-7, CM-8, C-18.37 and W-68 fixtures now distinguish early owner and admitted refusals, require verified capture attribution, and account for the outside-copy question. P65 distinguishes startup admission refusals from admitted delivery. Restore assembly refuses the gated rescan and withholds a malformed attributable turn's reason when accounting is blocked.
- The logged suite checks damage after configuration admission. The deletion suite checks the question's entry and repeat of the original token. The daemon and session suites account for refusals addressed to an established agent session. Point 9 updates help and implementation notes for the existing client request binding.
- The pre-change reproductions and the test and mutant results below are the tool-derived findings. No agents were delegated, and this report does not record an independent review.

## Verification and open evidence

The F155 reproductions ran five methods and exposed 16 assertion failures and one missing-row error. P74's targeted control passed 19 tests. The two strengthened W-66 and W-67 controls passed. W-67 crossed the real standby confirmation boundary and armed the mirror fault before rename after observing the saved event. The W-11 matrix checks the omitted-ID refusals and reaches all ten exempt handler effect boundaries. The three strengthened W-11 witnesses for backup run, restore acknowledgement, rescan and scope rotation passed. Live preparation kept its guard archive after reply accounting failed and made another on repeat. The kit witness cut first and later offers. The whole restore assembly run passed the continuity lost-acknowledgment case with the internal binding. Before-effect tests use injected boundary failures. The two F-B66-07 controls reached the fault through bare accounting at both fixture boundaries.

I used Python 3.12.16 and PostgreSQL 16.15 from the specified environment, Unix sockets where the paths fit, and at most two simultaneous `nice -n 19` test launchers. The fixture sentinel reported zero real-host probes.

| Whole module | Result |
| --- | --- |
| `test_p74` | 19 passed. The existing Gate B RPC admission witness also passed. |
| `test_logged` | 40 passed |
| `test_p47` | 92 passed on the final run. The first run also passed unittest, then its shell wrapper exited on a syntax error. |
| `test_p65` | 12 passed, including the killed-process restart matrix. |
| `test_daemon` | 36 passed |
| `test_opening` | 29 passed |
| `test_replica` | 96 ran. The initial run had six failures and three errors. All 23 continuity-logic tests and both WAL tests passed on retry. |
| `test_restore_assembly` | 70 ran. Three corrected cases passed on retry, and the added W-39 standby witness passed. Three scratch-restore cases could not reach their restore checkpoints. |
| `test_backup` | 146 passed |
| `test_backup_p51_policy` | 14 passed |
| `test_session_capture` | 55 passed |
| `test_deletion` | 89 passed |
| `test_contained_restore_db` | 17 passed after isolating each destructive restore fixture. The strengthened W-11 assertions passed on targeted reruns. |

The first replica run used a short scratch alias that the WAL spool rejected. The successful retry used physical WAL paths, PostgreSQL on loopback and short Unix socket paths for the fixture. The real-time test observed maximum delivery ages of 66.1 s during steady activity, 306.7 s after restart and 43.3 s in the idle case. The test ended after delivery under its default window.

The scratch-restore cases are `test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets`, `test_BK1_BK11e_stopped_instance_requires_live_owner_and_verified_archive` and `test_BK5_BK1_verified_remote_return_and_remote_scratch_read`. The program resolves the data directory before creating the per-job PostgreSQL socket. The resulting absolute path exceeds the Unix socket limit inside this workspace even with a shorter temporary-directory alias. There is no `test_restore_review` module. Restore-review evidence is in `test_contained_restore_db`.

**SERIOUS CHALLENGE · D4 evidence wording.** W-11 says to “require refusal without commit.” An agent or attributable captured turn with an omitted identity can still require a separate refusal-entry commit under point 3. A literal zero-commit reading cannot hold for those replies. The witness checks the operation's durable effect and binding, and subtracts only reply-accounting positions. The D4 evidence owner should clarify the sentence. The recorded multi-human `status` authorization limit F-RA28-09 remains open.

I produced, ran and reviewed synthetic implementation results. The null envelope uses the same fixture inputs on F155 and on P74 with ordinary ordering and healthy dependencies. It excludes scientific results, owner data and host, production custody, full-size timing, deployment and acceptance. The test runs used isolated fixture tenants, disposable services and synthetic data.

I compared two product variants, the F155 starting behavior and its P74 descendant, with intermediate debugging runs of P74. Each planted variant changes one rule in P74 and uses the same evidence fixtures. I evaluated 31 distinct fault variants derived from P74. All 30 retained variants failed their named witnesses. The W-66 fault plants a real fence in the permission write. A preliminary version called the wait helper with an empty cutoff. Its stronger replacement initially exceeded the fixture's send timeout, then failed the intended assertion with the fixture timeout widened. The legacy catalogue had 37 displaced anchors. P74 re-anchors 36 faults and retires the former pre-choice listing exemption fault. The combined catalogue contains 4,226 definitions with zero invalid anchors and zero Python syntax errors. The historical faults were checked statically.

I searched the available owner records, W26 checklist, D1 1.22 review, Amendment 16 review and Amendment 20 for held spans, hidden coverage, deletion markers, predecessor wording, paired studies, repeated offers and D2 §10.8 wording. The records carry D-209, D-214 and D-208 dispositions and open F-W26-01, F-D122-01, F-D207-R3-01 and F-A20-23. The original D-206 and D-208 records were unavailable in the supplied authority checkout, and GitHub issues and other branches were outside this search. I found no additional D1 or D2 tension in these reply, admission and request-binding changes.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `31f06987d369ca44c832cad1155653d08bb51c925131a5b7ecb881479550cc7c` |
| `src/upms/cli.py` | `3148484e1bfe055794c67018fcb136711e883c9665cca0221b8710248d463ad1` |
| `src/upms/daemon.py` | `1a5306a38bb5c72f36f40eec9fdd8564fea7e159612379e83d9484c39984f27b` |
| `tests/mutants_p74.py` | `e947b406f6fb1373235d4630649ec9fb5cc196a7a7ff244d7346517420928d4e` |
| `tests/review_mutants.py` | `dfbb4b56516d93fcdf785bb02ab56944a4e752b0aae0c76c821295afdbfd6f88` |
| `tests/test_contained_restore_db.py` | `9c00221f305b77aa7d78751f8b5b86e8e66b0fcdcb9fbb0bd20be53ba4f03a07` |
| `tests/test_daemon.py` | `70ca321da372d4702cc33dd6000906c2f6e47be96cbd2b4473161a9c750ad11d` |
| `tests/test_deletion.py` | `edcf013d725fccf1d05a0f9bc0c70d03497797c2b232d673f03b0c78bb75879f` |
| `tests/test_logged.py` | `03aa54a25d5f45905931d2e0eb6ddb1e3ba8d077762067e86d176700a77a0ed8` |
| `tests/test_p47.py` | `2ef35b3355db2149ca08987d82debbca2512bf8038b446874af6c57ef8e11c5b` |
| `tests/test_p65.py` | `7b5a809fa4eef535d85feaee38344b5898654743836f172a0dc757d0edc1215b` |
| `tests/test_p74.py` | `74cdd3732dcaad065127cce55e5712c7e79645a82c75da3979e99b24fd1f088c` |
| `tests/test_restore_assembly.py` | `9a0cfbb5facec93a4bee385e000cdd9ee3f8b1fabb2d26e2c04781fdf325a7ab` |
| `tests/test_session_capture.py` | `efe7944dfb5b83f5c116e5068880a7f883d35dc4ae84793eae08aaedb79b5645` |
