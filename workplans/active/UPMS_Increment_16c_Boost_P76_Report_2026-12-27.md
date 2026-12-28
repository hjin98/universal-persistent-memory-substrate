# UPMS increment 16c · P76 author report · 27 December 2026

SSDP 7.2.1 (no task or workplan sets a version). Parent F159. Author: Claude Opus 5.6. This is author evidence for Codex's review, not acceptance.

## 1. Every barrier reports its times (gap 6)

**What the texts ask.** D4 §13.2, Amendment 10 (D-221): "For every barrier the time from the request to the acknowledgement or the failure is reported, and in it, apart, the waiting for its turn, the writing up to the commit, and the time from the commit to the cleared fence; a phase that was not reached is `null`. The deadline below runs from the commit and is reported by itself." This is a duty of the product. I-5 asks for "Commit latency of release records and barrier acknowledgements with the real off-site target, for each barrier with the times that §13.2 names, failed ones included". Its loads, spans, plan and batch times (Amendments 10 and 18) are duties of a test run only. No sentence names a place for the report. §9.6 limits it: "**Logs and diagnostics** carry no content, identifier or query text: identities, counts and codes only."

**What was wrong.** The product reported none of these times. A caller could only take the whole.

**What changed.** `upmsd` writes one line to its log for each barrier:

`upmsd: barrier kind=redact outcome=acknowledged total=1.029 waiting=0.000 writing=0.847 fence=0.046`

The log is the least place: a field in the status, the result or the reply would change a contract. No migration, no text, name or key. The new file `barrier_times.py` holds the times of the request that runs. The other files say where a phase ends.

| Phase | From | To |
| --- | --- | --- |
| `total` | the request reaches its handler | the answer or refusal is made |
| `waiting` | | the operation lock, the commit lock, the lock of restore decisions, and settling an earlier entry of the log, up to the commit |
| `writing` | | the rest up to the last clock reading before COMMIT, from which the 2 s run too |
| `fence` | that reading | the fence is clear; `null` if it did not clear |

**Kinds.** Correction, language tag, redaction, deletion, tag, suppression, permission, scope configuration, session grant and the decision after a restore. I looked for others and found the scheduled deletion, which the purge controller runs: `kind=scheduled_deletion`.

**Readings of mine, for the reviewer.**
- §13.2 names deletion, correction and redaction as barrier commits. The brief lists more kinds, so all have the line.
- A scheduled deletion counts from the time it was due. Its delay and earlier attempts are waiting.
- A permission change advances the barrier epoch but fences no send right. Its `fence` is the time until its reply was checked.
- A repeat that commits nothing itself has no `writing` and no `fence`.
- A decision that sets an entry aside is no barrier. It gets a line only if it fails.

**Limits.** The time ends when the answer is made, not when the socket took it. The fence is looked at every 25 ms. If COMMIT succeeded and its reply was lost, `writing` is `null`. A restart forgets the times of a scheduled deletion that is not acknowledged; its row keeps `barrier_at` and `barrier_ack_at`. The commit lock taken by small internal writes before the commit counts as writing. Outside the report: the language identifier after a restore, and the restore record and review. They have no waiting request or no fence.

## 2. Clean-up

| Item | Result |
| --- | --- |
| a. `lifecycle.py`, the plan made again | Done, 6 lines fewer. The saved text is still compared with its digest in `find_staged`. **No test reached this branch.** I forced it and compared old and new in the same transaction: 39 plans, all equal. A new test drops the kept plan, and also damages the copy, which is refused until it is whole. |
| b. `opening.py`, "hand-written identifier" | Nothing changed. There is none, and `import os` is there. The review means the early retry in `poll`. Without it a repaired text could wait up to 60 s. A test holds that. |
| c. The older settings lock | Kept. The P73 review says by reading that it can go. It cannot, equally. Two first kit offers at once gave two different signing keys in 60 of 60 trials without a lock, and one in 60 of 60 with it. By reading, two changes without `expected_revision` both succeed now; one would get `revision_conflict`. The newer lock would make a kit offer wait for a stalled archive provider. Order today: older lock, newer lock, operation lock, commit lock. I found no cycle. |
| d. Others | The P73 review says "Nothing in P73's lines". P71R names only a and b. |

## 3. Tests

**The 500-token cap** is an additional regression check (F-TF-01), not a sentence of D4. The mean ran over scope identities too. An identity is the same on every page of a store. It is now drawn once from the seed, before I saw a size; the mean runs over tokens and clock only. The largest page measures 493.75. Over 60 other seeds, each with one identity, the largest page measured 493.4 to 501.4, and 2 of 60 were over 500. So the cap has almost no room, and some identities pass it by about a token.

**Long redactions.** `test_p17_…` stays at 4,000 spans, which open at once. A new test holds a waiting redaction to 2 s again, with a small deletion behind it and one sent during its last batch (I-5). It has 18,290 spans by default and 182,909 at `UPMS_LARGE_TEXT_BYTES=10485760`. The opened spans are compared with the original's.

**The stale page after a restore** (added by the coordinator). The old test failed in 6 of 40 repeats on the first page. **The page is right.** Amendment 2, §10.8: "If the leading checkpoint does not fit by itself, use §10.10 recovery without serving a hit ahead of it." Amendment 16, §11.1: if no permitted item fits, the notice goes out "at the unadvanced cursor" with bounded recovery. W-63 (e): each `get_context` with a start names it in data and text. So the page has the notice, "Changes since checkpoint …", no row, `budget_limited`, and one call at `index`. The old fixture lay on the edge of 1,500 tokens.
- The test now has a shorter checkpoint, which always fits, and a longer one, which never does. Each has one lawful form. For the longer one the test requires the notice page, its size as sent and its recovery, and follows that to every hit. All rules of F-B28-07 stay for both.
- The fixed part grew since F90 by about 26 tokens: 12 in data and 14 in text. All of it is the second sentence of the notice, ordered by Amendment 16 (D-228). I found no other growth.
- 30 repeats passed, 10 in each of 3 stores. With 40 repeats of the old test in one store, later pages of the last repeats failed too: each repeat adds hits to the walk. I did not prove that cause.

## 4. Two failures that came with the merge into F159

Both also fail on F159 without P76. I changed neither.

**F-P76-01, a product defect: a removal misses its 2 s behind a coordination record.** `test_p36r_removals_go_before_a_record_and_a_close_that_waited_over_a_minute_behind_a_lock` fails every time (F159 and P76). It passes on F145, F153 and F158, and with F158's product code under F159's tests.
- Since F159, `daemon.py` (`_dispatch`, `stored`) keeps source custody through the whole of `record_coordination`. When a removal arrives, the record gives way in `committer.wait_for_barriers()` (`coordination.py`, `_write`), still in custody. The removal then waits for that custody. Each waits for the other until the 2 s are over.
- Both removals commit, but their answer is `barrier_deadline_failed` (D4 §13.2, §16).
- Check: without `record_coordination` in that custody, the test passes. That is a proof of the cause, not a repair: the custody was added so that a stored key offer is not used after a removal.
- A repair probably gives up the custody before the wait and prepares the record again. This belongs to the piece that repairs `committer.py` and `daemon.py`.

**F-P76-02, a stale test.** `test_committer.KeyCacheBounds.test_p55e_U2_the_check_is_the_last_act_before_the_commit` calls `writer._removals.add(conn)`. `_removals` is a dictionary since F159. The line would be `writer._removals[conn] = frozenset({"scope"})`. With it the test passes in a copy.

## 5. Measurements

One redaction of 10 MiB (182,909 spans, 3,999 removed ranges), old and new code in turn, in seconds. Processor time is that of the test process with `upmsd` in it, without PostgreSQL.

| Code, order | redaction | small deletion behind it | deletion in the last batch | wait to open | processor time |
|---|---|---|---|---|---|
| old, new first, 5 pairs | 1.22–1.45, median 1.26 | 1.04–1.23, median 1.09 | 0.38–0.49, median 0.46 | 26.89–30.75, median 27.86 | 13.18–14.79, median 13.71 |
| new, new first, 5 pairs | 1.16–1.35, median 1.30 | 0.99–1.19, median 1.10 | 0.40–0.64, median 0.45 | 27.47–35.39, median 28.53 | 13.04–14.76, median 13.81 |
| old, old first, 4 pairs | 1.14–1.33, median 1.28 | 0.99–1.16, median 1.10 | 0.39–0.55, median 0.46 | 27.24–29.80, median 28.14 | 12.73–13.95, median 13.57 |
| new, old first, 4 pairs | 1.29–1.77, median 1.50 | 1.12–1.57, median 1.30 | 0.38–0.64, median 0.50 | 27.01–40.02, median 27.92 | 13.38–14.59, median 13.97 |

The first five pairs are the fair ones. They show no clear difference: the medians are 0.04 s apart, within the spread. The four pairs before them were not: the old copy had compiled files, the new one had none and always ran second, and another of my test modules ran beside most of them. New was slower in three of the four. All 18 runs stayed under 2 s.

The host had other work (load about 20 to 50). These numbers do not replace I-5 with the real off-site target, which has not run.

## 6. Runs

Host PostgreSQL 16, in the sandbox, nice 19.

| Module | Result |
|---|---|
| `test_daemon` | 36, OK (skipped=4) |
| `test_release` | 23, OK |
| `test_logged` | 40, OK |
| `test_lifecycle` | 28, OK (skipped=2) |
| `test_opening` | 33, OK (skipped=1) |
| `test_increment11e_repair3_db` | 6, OK |
| `test_deletion` | 94, OK (last edit included) |
| `test_committer` | 46, FAILED (errors=1) (F-P76-02) |
| `test_large_capture_db` | 44, FAILED (errors=1, skipped=2) (F-P76-01) |
| `test_contained_restore_db` | 17, OK |
| `test_overview` | 98, OK |
| `test_restore` | 62, OK |
| `test_p47` | 95, OK |

`--check-anchors`: 4,384 definitions, 0 invalid. All 26 mutants `p76_` fail on their tests, listed in `mutants_final.log`. Existing mutants whose anchors moved or whose test I changed were run again and fail: `p17_scheduled_deletion_not_announced`, `p43r_parts_forgotten_at_the_entry`, `p43r4_resolution_hides_a_payload_fault`, `p32r2_a_fixed_line_uncounted`.

Not run here, for want of Unix sockets: `test_daemon.SocketCases` (3), `test_daemon.InitCase` (1), `test_lifecycle.SocketBarrier` (2), `test_opening.OpeningReplica`, `test_large_capture_db.Processes` (2). Please run them outside. The other modules of the suite were not run.

For a short time I ran three or four test processes at once, against the limit of two.

## 7. Changes

Product: **net 94 lines more** (116 added, 22 removed): `barrier_times.py` 73 new; `committer.py` +7 −3; `daemon.py` +12 −3; `lifecycle.py` +1 −7; `logged.py` +5 −3; `purge.py` +16 −4; `restore.py` +2 −2. README lines are not in it.

| File | SHA-256 |
|---|---|
| `src/upms/barrier_times.py` | `cac65477fc478db85b5d36f813daae95a0ae65274192df52e0f3e64f244d1a5b` |
| `src/upms/committer.py` | `ab498497e257b18fdc5f54ddec45bfeaef6a8421bbbb66cb7171e167f57692f7` |
| `src/upms/daemon.py` | `61768752826fac8d8478ec32f6660f73842cc9c5e8acc2723414cf85292f651f` |
| `src/upms/lifecycle.py` | `05f501908854d02eefe7410a7d6f2199565ff921af2a925443a9be6eebd4381d` |
| `src/upms/logged.py` | `efc9953fc47bbbf9556b7bad19e3575efe85cc0e0a6971d3a0947b28e7c0e820` |
| `src/upms/purge.py` | `4f3c3c738b858359a2315df209a653cc7949675c2874852594bbefabbabd938a` |
| `src/upms/restore.py` | `c460bf8037b64b184a63d95deb5ff79714c13dfbc20f5a65c4ffc5fdab7afdbe` |
| `src/upms/README.md` | `14b7d0bf3338076a111cb739eff3aafd08f82dfa4ff1f85389a706fa3f9abb9c` |
| `tests/README.md` | `ee40555d78aa8dcbd4258b6081683b5b96ec434665a85078b89da0667f6ec50a` |
| `tests/review_mutants.py` | `58e047b78bad0ffaa6b85e20eff036cfaa12b802372546968d3d2d947f9d4247` |
| `tests/test_contained_restore_db.py` | `6d80e25ecde845a8f7bf4c888bbe830e3b4bff7e88482f12c76cbca34d9e4075` |
| `tests/test_daemon.py` | `1f66bd025a8081d576e8c778333ee934c28b70d2d324763a45845d036d50c8ef` |
| `tests/test_deletion.py` | `43e1e5e05f2ef671ee0ec2c6c354f40a2647288951de9b6895731143e8e47950` |
| `tests/test_increment11e_repair3_db.py` | `5b5b878ff34b38d409b2389fe602f448269684f49b388cd8d02d24aaec5e2da6` |
| `tests/test_large_capture_db.py` | `8fbcdd7c750ee7969e324ec672fd72d6852e4367e2e11c005349bb2db3d1d17e` |
| `tests/test_opening.py` | `b09cc73d474ca0f34ff87c0beb9a659bfe9a24a2c7e4e00a6512dbdafb2d5070` |

## 8. The four answers

1. **Findings.** F-P76-01 and F-P76-02 above. Also: no test had reached the plan made again; the 500-token cap has almost no room; the older settings lock is needed. No Serious Challenge. I launched no agents.
2. **Realized results.** I ran tests and timings of the software. No scientific result, no gate evidence. Not examined: the real off-site target, I-5 under its usual load, Unix sockets, the whole suite.
3. **Variants.** One form of the product was built and changed after test runs; none was chosen by a measurement. The size test's identity is the first draw of the seed, taken before its size was known; the 60 other seeds were only looked at. The stale-page test's two checkpoints were sized by looking at pages, so that one is clear of the edge on each side. No held-out data exist.
4. **D1/D2.** No consequential judgment here rests on D1 or D2. Tensions named in the P73 and P75 reports: F-W26-01, F-D122-01, F-A20-23 and the wording F-D207-R3-01 open; SC-16C8C-01/F-080-01 settled by D-209; F-A4-14 and F-A4-21 by D-214. I made no new search of D1 or D2, and the D2 1.18 package is not in this tree.
