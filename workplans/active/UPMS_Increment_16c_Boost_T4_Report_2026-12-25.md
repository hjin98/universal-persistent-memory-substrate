# Increment 16c · Boost T4 · acceptance tests · 25 December 2026

Sol, implementer. SSDP 7.2.1. D4 0.85 and evidence 1.89 as amended through 6 are the basis of this brief. The two Sol reviews of 25 December supply the findings. Independent review by Claude and owner acceptance are pending. The work changes the observers and fixtures only. F-CTR-03, F-B3-01 and F-B3-02 remain with their assigned pieces.

## What distinguishes a wrong implementation

Rows refer to the two supplied reviews. A name in backticks designates the suffix of a `t4_` entry in `tests/review_mutants.py`.

| Finding | Added observation and failure it exposes |
| --- | --- |
| CTR-01 | After each restart, compare every tombstone with the fixture revisions and deletion ID, retaining the one-position check. Read a distinct principal’s unrelated scope each time. A deletion of the survivor or misassigned barrier fails (`barrier_identity`). |
| CTR-02 | For every retired position, inspect the transport frame, absent delivery right, both absent bodies, envelope shape, token error and zero charge. A query echoed beside the error fails (`refusal_sibling`). A fresh search has a distinct source. |
| B3-05 | Check all three public statuses each hour after a miss. Follow exact and semantic continuations after the barrier, each tier restart and final purge. A semantic-only hit and a target-specific excerpt are positive controls before deletion. Suppressing the miss (`hidden_miss`) or returning a payload without its ID now fails. |
| B3-06 | T97 inventories every eligible event, including notes, renderings, corrections and redaction replacements. It reads corrections against fixture text after maintenance and checks the witness still has no right at the later processing commit. A missing correction, a substitute payload or an invented record fails. Arrivals occupy day buckets across each calendar month. |
| CTR-04/05 | V-16 binds synced file bytes to the name. Same inode, same length and restored mtime cannot earn the earlier time. A skip or missing, empty, short or mismatched deadline record cannot qualify a case. The observer controls inject hostile writes and test results directly since the registry mutates product source only. |
| CTR-10 | BK-2 pairs each submitted text with its own acknowledgement, then expands that revision on the restarted instance. Reversed capture bytes fail (`reversed_capture`). |
| CTR-06 | TE-02 counts the actual MCP JSON and rendering independently, including search’s separate structure charge. Check every page’s marks, rendered notice and exact target multiplicity. A duplicated final row (`preview_duplicate`), a missing qualification or a false size now fails. The preview text is a notice. Individual effects and labels are in JSON. |
| CTR-07 | A separate task funds setup. A required token precedes every changed-set confirmation. Two exact confirmation retries race four reads, retaining the original four-read race. Check task totals and absence of deletion. Refusal at zero budget now fails (`spent_confirmation`). Raising the one-token ceiling fails at all three balances. |
| CTR-08/09 | Bind each coordination line by its handle to its value, author, status and decision labels (`decision_line`, `quiet_decision`). W-4 hashes original and case-folded words before the plaintext exclusions. The negative control plants the short inner word’s digest directly in a synthetic log. |
| CTR-11 | Open the resumed transport after the first eight reads. A source replaced by an earlier receipt or a used session that loses its identity fails (`resume_after_use`). |
| B3-03 | X3 pins the capture marks, policy, model files and program specification independently of the attempt rows. A child probe compares the actual model passages with both fixture notes on each attempt. Incorrect exclusions and a common wrong version fail (`wrong_program`). |
| B3-04 | Keep L1 and exercise L0 at both sides of 1,000 commits with a positive population, barriers and page checks. A falsely current L0 fails (`l0_fresh`). The clock remains frozen. |

BK-10(i) checks the exact original and replacement displayed before the answer (`pending_targets`). T13(d) decrypts two distinct post-base captures and compares their bytes. T145 checks the complete revision set at four stages in an isolated seeded fixture. T159 checks the pre-index language and month windows (`language_blind`). W-18 starts deletion during growth and probes each tier at the reserve. Existence alone missed payload aliasing, a shared snapshot hid unrelated loss, totals hid exchanged populations and a generic refusal hid tier-specific admission.

## W-22 corrections for the map owner

- **T17 and T169** — qualify executed coverage. The original T17 run skipped the exhausted confirmation as the paired edit demonstrates. The repaired matrix observes each call. Concurrency covers four reads and a mixed race with two confirmations. Leave coverage of every producer in every concurrent combination open.
- **T149 and T170** — cite `RetrievalCases.T149` for four source reads before and after simulated compaction and after a later same-key reconnect. The MCP fixture models forgotten context. Actual client compaction and preservation of the key remain open. Keep T149 partial and qualify T170 accordingly.

## Runs and limits

I ran the changed cases with nice priority 19 and local TCP PostgreSQL. The targeted controls passed across separate invocations, including ten archive cases, both replay readers, all accounting and purge cases, the physical cut, both size-bound fixtures and five log checks. The 20-second BK-2 stall recovered all 20 texts. The offline V-16 cases and accelerated path passed. I tested the real-time judge with injected outcomes. The real wrapper starts three cases together and was outside the two-process run limit. Full credit needs the real 900-second window per case and 600 scheduled BK-2 captures during ten minutes.

T145 ran 1,000 plans at four stages on 12 records. The separate seeded class prevents earlier tests from adding five revisions. T159 ran at 240, T168 at eight deletions with an empty environment prefix, and W-18 at 4 GiB on two successful runs with 64 MiB left before reserve. W-18 initially hit capture priority before the disk check. Bounded retries now require a disk verdict for each tier. T97 passed 120 arrivals plus two burst deletions. At 2,400 arrivals all monthly checks including corrections ran before a bad test table name stopped the final release-right query. I corrected it and reran the smaller year, where correction counts round to zero. The default year remains incomplete.

Full runs still require 100,000 records for T145 and T159, 100,000 plus a 1,000-deletion burst for T168, 100,000 arrivals and a July burst of 1,000 for T97, and the 12 GiB W-18 workload. T97 checks the local inventory. The service inventory report and joint overload/crash schedule remain open.

## Mutation evidence

**All 13 registered edits passed the earlier method and failed the revised method at the intended assertion.** I applied each registered T4 edit independently to disposable copies of this tree’s source and ran its named method via `python -m tests`. The comparison used the earlier module from the merged M export with current support files. I checked the named failures in the logs. The refusal-sibling edit also triggered a later restore error after the frame assertion. The final `--check-anchors` found 2,380 definitions and zero invalid anchors. The old test already caught a raised one-token limit with ample funds, so I removed that exploratory edit. Only the revised test caught it at zero. An earlier version of the masked miss covered all hours, so I restricted the fault to the first missed hour. In all, 15 hand-edited product descendants of the same T4 input, including those two exploratory edits, plus one unchanged control. Five earlier probes also removed selected checks in test copies. All choices used observed outcomes.

Observer faults use direct controls for V-16 and W-4. The status edit isolates the first missed hour. The mixed T17 race depends on interleaving, so the paired edit targets the skipped call. T13(d) reuses the reversed-byte failure mechanism in a different recovery path. T145 needs a disappearing survivor shared by both readers. W-18 needs a timed admission during concurrent growth. T97 needs age-selective loss after maintenance. Injecting these by fixture identity or changing the shared setup could fail before the relevant observation. The last three checks lack paired results. A semantic-only echo needs a later-page response with its handle stripped. The status edit tests the other half of that finding.

## Material findings and provenance

No F-T4 product failure survived the corrected controls. Tool findings include the skipped T17 call, the shared T145 population, the W-18 priority race and the T97 inventory and query errors. Test setup, observation and scale limitations are recorded above. I produced, ran and reviewed synthetic results and reviewed both prior reports. No agents participated. The null envelope is limited to the checked local fixtures, schedules, windows, pages and payloads. Loss, disclosure, wrong deletion or false durability credit would be material. No inference to real data, service qualification, unseen variants, study results or a held-out sample.

I searched the W-22 tension register, semantic history and the supplied reviews. D1 §11 hidden work and the waiting-span reading have SC-16C8C-01, F-080-01 and F-A4-14 settled as recorded. F-D122-01 is editorial debt. D2’s SC-D205-R3-01 is answered. F-D207-R3-01 and the single-span evaluation limit in Amendment 6 remain open. F-FS7-04 and F-FS7-02 concern scale evidence. I found no new D1 or D2 conflict. I could not reach branch-only records, private discussions or the earlier private probes. No independent study replay.

### Review and map inputs · SHA-256

```text
8a55bff9a67a5b152c66cb649947b6040106c591876e293def491e27900e2154  workplans/active/UPMS_Increment_16c_Closure_Tests_2_to_6_Sol_Review_2026-12-25.md
0226a57ee9aed05fce6a2f793f21bed11ae314632a3d338eda6509956c0798c0  workplans/active/UPMS_Increment_16c_Boost_T1_T3_Sol_Review_2026-12-25.md
e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b  workplans/active/UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md
```

### Changed files · SHA-256

```text
38b88b6f7fc6ef2e31fb0b4037914dbbc9de4806b53ff83ae1b57a3131be9d9a  tests/README.md
5c27a57f3c986681b58ed360cf7a884523dc3e7258e63904f4273c41cfefc63d  tests/log_custody.py
2b081ba8f7537e09908664074f7a261dec0cdbbf3521be21714cfa10b3f2c839  tests/review_mutants.py
eee4a16e82b4836ea67f1b986439b58507929b7165ac3333156e239e38befc6b  tests/test_allocation_growth_db.py
adae45f5c0d168ef4e63b2f2cee1943cb661e5063003994994af0adc073a9d94  tests/test_contained_restore_db.py
ab6bfcb0fcd60ccc6a061df9d52a82ff5b9c859a541d145cd101d8ccbf9270fe  tests/test_increment16c5_db.py
f80adf5e79169fc7cb6e5a7c7c8805c99ab6c2c1a8a896341e9c654a874754c7  tests/test_increment16c6a_db.py
08af8ec927cca0a0b1c6064360c87b9d7c07af41430e928df2a2718f6242c98c  tests/test_increment16c8a_db.py
3cbcbdf5544d040b0f85b8fd4d5ec3e07be418772b903fe0d55b5c63c9d4b7a8  tests/test_increment16c8b_db.py
bb54a5fdec64d45ea081f9f7259d8e2b43b89b1fd44926032b97f221d1c4f79b  tests/test_increment16c8c_db.py
6c90d3e46c76106da63b051249338d63a8a7a784e2b15e4e28f151d9475b226b  tests/test_increment16c8d_db.py
9926ceaff66997bffa57a8265dd58161304403da00c5d750852a2354efa3a692  tests/test_log_custody.py
4c40a11601442f5c8d393d6a262effdcdd17f61ca87bffda21332f39df4a4f51  tests/test_overview_replay_db.py
65b118c90d78526696610002f30ab5b8b2a9e372f011dda75cb86d4c7f30de03  tests/test_replica.py
e533f48ef2add846b87fc1ef8be78486eb5ff7d2a68a8a884a1d65eef1e10e1c  tests/test_restore_assembly.py
cea1d40f8eec9521fb4a836ccd5c9a0e9289dbacbb0105fc4492d2b161ba3817  tests/test_stalled_upload_db.py
```
