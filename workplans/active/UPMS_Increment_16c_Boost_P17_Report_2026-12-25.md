# P17 · Repairs of P9 and P15 · 25 December 2026

SSDP 7.2.1 · D4 implementation. Author: Claude. Base: the tree F18. Read against D4 0.85 §§6.2, 9.6, 12.5, 13.2, 14.5, 16 and 18 with Amendments 1 to 6 and 8. This text is a proposal until an outside reviewer has read it and the owner has accepted it.

## Result

- **One target is not reached for the largest texts.** A redaction, and any barrier beside it, stays within 2 s up to about 12,000 spans. A text of 182,909 spans (10 MiB) needs 22 s. No repair without a new sentence in the texts can change that. The question to the owner is below.
- All other findings are repaired, or their limit is now stated.

## 1. F-RP15-01: a redaction of a text with many spans

**What was wrong.** A redaction copies the spans of the old text to the new one while it holds the commit lock. It did this with one statement for each span. It also compared each span with each kept range. A redaction may name 4,096 ranges, so this second cost can be the larger one. The review did not name it.

**What changed** (`lifecycle._copy_spans`, `Txn.insert_all`, `capture.py`).
- All rows go in one COPY statement.
- The kept ranges of a span are found by a binary search.
- `insert_all` gives way to a waiting barrier only when its caller asks for it with `give_way=True`. Only the capture does, and it catches `YieldCapture`. A redaction does not ask, so it cannot give way to itself.

**Measurements** (load 23 to 25, synthetic text, the language identifier replaced, one run for each cell unless two values are given). "Beside" is a correction of another note that arrives 0.05 s later.

| Spans | Removed ranges | Code | Redaction | Beside |
| ---: | ---: | --- | ---: | ---: |
| 8,000 | 1 | old | 2.67 s | 2.65 s |
| 8,000 | 1 | new | 1.29 s | 1.29 s |
| 17,000 | 1 | old | 5.36 s | 5.33 s |
| 17,000 | 1 | one COPY for each 1,024 rows (trial) | 2.56 s | 2.55 s |
| 10,000 | 4,000 | old | 9.07 s | 9.05 s |
| 10,000 | 4,000 | new | 1.51 s | 1.49 s |
| 10,000 | 1 | new | 1.29 and 1.53 s | 1.30 and 1.51 s |
| 12,000 | 1 | new | 1.73 to 2.04 s, four runs | 1.72 to 2.03 s |
| 13,000 | 1 | new | 1.82 and 1.96 s | 1.79 and 1.94 s |
| 182,909 | 1 | new | 21.9 s | 21.9 s |

- **The largest text that holds** has about 12,000 spans on this host at this load. That was 680 KB here. One of four runs at that size took 2.04 s, so there is no reserve.
- **Why no faster form exists here.** One row costs about 0.11 ms, and almost all of it is the database's own work. In a trial table of 17,000 rows the exclusion index took about 60% of the insert time and the language check about 45% (the two trials overlap and are noisy). The foreign keys come on top. Only a schema change removes these. `INSERT ... SELECT` was as slow as COPY.
- **Why the rows cannot be written earlier.** A span row needs its `record` row (foreign key), and the record becomes visible when it is committed. §12.5 publishes the replacement and commits the barrier in one transaction.
- **Corrections** do not have this cost. A replacement has one span. A language-tag correction and a replacement of a text with 18,000 spans are each tested against 2 s.

### Question for the owner

§13.2 and core §14.2 set a target of 2 s for the acknowledgement. §12.5 and core §12.5 put the replacement and the barrier into one transaction. For a text with more than about 12,000 spans both cannot hold. **Which one gives way?**

No text says when the 2 s of the *target* begin. The *deadline* of `barrier_deadline_failed` runs from the barrier commit (Amendment 4, item 1), and it holds today at every size. I measured the target from the arrival of the request, as the task asks.

1. **The replacement comes later (my recommendation).** Add to §12.5: "When the original has more than 10,000 spans, the canonical transaction commits the original's deletion barrier and the replacement without its spans. The redaction is acknowledged when that commit is durable and its fence is complete. The spans follow in bounded transactions, each of which lets a waiting barrier pass. Until the last one the replacement is not served, and a read of it answers `payload_unavailable{reason: redaction_in_progress}`." This protects the removed words within 2 s for every text. The retained words are missing for some seconds. It needs a durable mark, so probably a schema step. Core §12.5 needs the same sentence, so this starts at D3.
2. **The target has a limit.** Add to §13.2: "The target does not apply to a redaction of a text with more than 10,000 spans, nor to a barrier that waits for one." This needs no code. The removed words can then still be served for up to 22 s after the request.
3. **The text has a limit.** Add to §8.2 a largest number of spans for each captured text. This also ends the starving of large captures (F-B6-03), but it refuses some texts that are accepted today.

This is a gap between two sentences and no contradiction in the science or the method. I raise it as an open **SERIOUS CHALLENGE to D3/D4** (core §§12.5 and 14.2, D4 §§12.5 and 13.2), next to the one of P15.

## 2. F-RP9-01: the exact repeat of a committed switch

- A stored result of `backup_config` now returns while the scope is contained. The faulty call of `entry_scope` is corrected.
- **Exception kept:** if restore left this very entry unresolved, its repeat stays refused (I-49, F-R6A-01).
- **A second fault, found here.** The daemon filled a missing `expected_revision` from the *newest* configuration. After the commit that is another number, so the same request was refused with `idempotency_conflict`, contained or not. The daemon now fills it as for the first call (`LoggedOperations.first_entry`, `backup.current_config(through=...)`).
- **Remainder.** A repeat that confirms a new recovery key is still refused with `kit_not_confirmed`, because the code is held in memory once. That is no switch.

## 3. F-RP15-02: a deferred note with several hundred spans

- One step now takes up to 512 due spans and 64 KiB of text, and always at least one span. One process identifies them one after another and answers after each one.
- The step stops 5 s before its key lease ends and publishes what is finished in one commit with one barrier. The spans left over stay due. Such a step is recorded as `partial`, an outcome that §5.2 already has.
- If not even the first span was finished, only that span waits. A failure before the identifier (lost payload, expired lease) concerns the whole step.

| Note of 300 spans | Old, one step | Old, whole note (projected) | New, whole note, 0.5 s pauses included |
| --- | ---: | ---: | ---: |
| 12 KB | 0.37 s | 4.3 min, 300 barriers | 1.6 s, 1 barrier |
| 936 KB | 0.41 s | 4.5 min, 300 barriers | 18.3 s, 15 barriers |

800 spans took 3.5 s (32 KB, 2 steps) and 18.7 s (928 KB, 15 steps).

## 4. The low findings

| Finding | Repair |
| --- | --- |
| F-RP9-02 | The switch passes the containment only if targets and keys equal the current ones |
| F-RP9-03 | Not changed. The limit of about 45 s for one split is now in I-97 |
| F-RP9-04 | The standby session starts in UTC. I-70 names the sessions that do not: replication and the private server of an upgrade. That they calculate no days is the reviewer's reading; I did not search again |
| F-RP15-03, too few | `set_permissions`, `set_scope_config`, `set_session_grant` and the start of a scheduled deletion now count as waiting barriers |
| F-RP15-03, too many | **Stays, and is stated in I-128.** A request still counts from its arrival, before its rights are checked. Counting later leaves out the steps after the commit, or needs a second mechanism in files that P12b and P16 change now |
| F-RP15-04 | The test also asserts that the capture began again. With the fault it fails there at any speed |
| F-RP15-05 | I-188 says that the same request can be sent again and that `upms add` does not repeat it |

## What is checked

New tests: `test_p17_*` in `test_large_capture_db` (5), `test_language_worker` (2) and `test_deletion` (1). Extended: `ContainedSwitch`, `SessionZone`, `test_BK8_reauthentication_and_kit_leave_no_secret_in_the_log`, the three runs of `BarrierArrival`. `test_p15_progress_survives_an_expired_lease` now sets the step to one span, since it checks steps of one; its assertions are unchanged.

## Runs

At most two test processes at once, load 14 to 25, TCP connections.

- **Passed:** `test_logged` (21), `test_deletion` (42), `test_archive_ops` (33), `test_bulk_delay_db` (5), `test_committer` (23), `test_increment16c5_round1` (12, 2 skipped), `test_language_worker` (26), `test_large_capture_db` (19, 2 skipped), `test_increment16c6b_db` (19), `test_backup` (115), `test_replica` (71, 36 skipped), `test_daemon` (35, 4 skipped), `test_structure` (9), `test_gateb_routing` (69).
- **One failure that I could not explain.** `test_lifecycle` (24, 2 skipped): in the first run `test_SUPP1_context_overview_history_expand_lift_and_retry` did not find the two suppression lines in the overview. Afterwards the whole module passed three times here and three times on F18, its class passed three more times on each, and the test alone once on each. I do not know the cause. The overview has a time budget, so a loaded host is possible, but that is a guess. My changes do not touch `overview.py`; `suppress` goes through a code path that I did not change.
- **Slow, not by this piece.** `test_bulk_delay_db.ThousandEvents` takes 28 minutes on both trees (1,691 s on F18, 1,693 s here, side by side). `tests/README.md` says about seven.
- **Not run:** the whole suite, the 10 MiB size of the capture tests, and tests that need Unix sockets: `test_large_capture_db.Processes` and the skipped ones above. They should run outside, because `language_worker.py` changed.

**Mutants.** 14 new ones with the prefix `p17_`. Each fails at an intended assertion. `p15_barrier`, `p15_progress`, `p1_text_held_past_its_lease`, `p1_text_before_dump_protection` and `o5_q45_stale_detection_overwrites_correction` were run again, because their code or test changed, and also fail. `--check-anchors`: 2526 definitions, none invalid. `c16c6b_detection_overwrites_correction`, in the older list, got a new anchor and was not run.

## Weak points

- The tests of 2 s can fail on a correct product under heavy load. The largest value in a passing run was 1.50 s. The faults themselves are also detected without a clock or by processor time (3.4 s against a limit of 1 s).
- The sizes are for one kind of text on one shared host. More free processor time gives better numbers.
- `STEP_SPANS`, `STEP_BYTES` and `STEP_MARGIN` are my choices. I tried no other values.
- Not checked: a live replica, processes over Unix sockets, a real index worker beside the deferred lane, a restore from an archive with a large redaction pending.
- `wait_for_barriers` still has no limit of its own (P15 review, answer 3). I did not change it.
- `c16c6b_poll_ignores_damaged_body` in `tests/mutants_increment16c6b.py` has an anchor that no longer occurs in `index_jobs.py`. I did not touch either. It belongs to an earlier piece.

## Small edits in files of other pieces

- `committer.py`: `insert_all` only.
- `daemon.py`: the list of barrier requests in `handle`, and four lines in `op_backup_config_set`.
- `purge.py`: one `with` line in `tick`. `replica.py`: one option in `Standby.connect`. `backup.py`: one argument of `current_config`.
- `worker.py`, `release.py`, `restore.py`, `keys.py`, `search.py`, `overview.py`, `deletion.py` and `index_jobs.py` are not changed.

## The four questions

- **Findings.** The limit of 12,000 spans; the cost of many ranges; the second fault in the repeat of a switch; the stale mutant anchor. I launched no agents.
- **Realized results.** No scientific results and no gate evidence. I ran tests, planted faults and time measurements on synthetic texts. Not examined: the points under "Weak points".
- **Variants.** For the span copy, four forms (one statement for each row, COPY in groups, two forms of `INSERT ... SELECT`), at 8,000 and 17,000 spans. I chose by time, and COPY because it is the smallest change. After results I changed tests: a German sentence below the 0.8 limit was replaced, a query got an order, and four tests got an assertion that does not depend on time. The first measurement with many ranges was invalid (a cut inside a character) and was repeated.
- **D1/D2 authority.** No consequential judgment relies on it. The 2 s come from core §14.2 (D3).

## SHA-256

```text
3ac32349656c7758a2e0452eb6efa6d36723c1b14081a72e373f39db7be945e0  src/upms/backup.py
1ce8c4c7d7d1edf63cf7fc9dc30fe90a69c89ebbdc1c74334258d5d6b191518e  src/upms/capture.py
55ef2259236f8ad52648b83e9de6ddbb15a8a69bb6d7fa6ab2fa84cb23d710cb  src/upms/committer.py
a9e0ae867592ceb7069bf54166f4a233326ddce86aa4f7d00e8acee01e6ff14d  src/upms/daemon.py
795b1ca1abfec5e1eba500774e85756df5e90a3330947f83314a49c8d35b12ff  src/upms/deferred_language.py
6ac53961a2e73f78a8aaa28970121297309d2809869f1a798e65061973eea540  src/upms/language_worker.py
6bd01418292d29d61d394481be536d4523c8b083979886fbb7ce32f3236d85b8  src/upms/lifecycle.py
0f644bcccd48bce1f52b57d6d4d737bafd0aa8dc6b610a8ecd00c1616e8a5f33  src/upms/logged.py
c8efd334475615ecaebf8c976a8bdca78489f15f2fb5337fa1434b99f73c1d5a  src/upms/purge.py
f6cc33f3b2bab97a862af172e444e0994e987865de33711b0c3942d91b238476  src/upms/README.md
e66401bcf1bc27b7080038b90623f8d06d48c2a9667eaf85fed6a84695fb9643  src/upms/replica.py
4739e3914262765ebcb5c4bdb81cf82b61fe0ac619bcceeeba5d220af0327d72  tests/mutants_increment16c6b.py
5202bcb8e945023051d4bcc25949db375fc6d777625bb2084973c158243ca1ca  tests/README.md
b6004a8ce3dc63293d05be3c67abcc21583721e71ec81ed16e4acf9d969d68cd  tests/review_mutants.py
564dc15be7212cb8019c354b272ce6bff85a3c03d68a9a149cbe97fd576610bd  tests/test_archive_ops.py
cc1613944a375f47039b6b4549300cca058342c1974bf1d8765540c144d03802  tests/test_backup.py
4a8f11ec01da264508f6493ce93865d99140f3128094e30e6566ce94500a908c  tests/test_daemon.py
1fbc619902b30336d62a3e4b51bc5072167884adeac50093378778d46820b6cb  tests/test_deletion.py
99b1c8d1b3758d649f19b89332c4747b9c2acd2fe5e9adfdc9b70b2bb50e34c0  tests/test_language_worker.py
7bae09ea038a451b082479b57e0fd6f6578f3706462abb88e41dc9a84c3296f5  tests/test_large_capture_db.py
```
