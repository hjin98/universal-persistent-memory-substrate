# P9 · Review by Claude · 25 December 2026

SSDP 7.2.1 · D4 implementation review. Author of the code: Codex. Reviewer: Claude (other model family). Read against D4 0.85 and evidence 1.89 with Amendments 1 to 6 and 8.

## Verdict: NO-PASS, narrow

All four named repairs work. One path that the first repair opens ends in an internal error (F-RP9-01). The repair is two short edits and one assertion. The other findings do not block.

## Findings by weight

**F-RP9-01 · medium · `src/upms/logged.py`, `run`, the branch for a request that already has a result (lines 228 to 233).**
- *What goes wrong.* The owner switches a lost replica off while a scope is contained. The switch commits. If the answer is lost and the same request is sent again, the service fails with `TypeError: 'Entry' object is not subscriptable`. The owner does not get the stored result that §6.2 promises. The replica is off and no data is lost.
- *Cause.* The line passes the log entry itself to `entry_scope`, which needs its body. The line is older than P9. Before P9 a switch-off in this state was always refused, so a stored result could not exist for it.
- *How I know.* I ran the switch and then the exact retry in a copy of the test's fixture. The first commits, the second raises.
- *Reach.* The command line makes a new request identity for each call, so only a client that repeats its request meets this. A repeat from the command line is refused with `restore_unresolved`, although the replica is already off (by reading).
- *Shortest repair.* Use `entry_scope(logged.body)` in the error, and let a stored result of a switch-off through this check, as for a new one. `disabling` itself cannot serve here: it asks for an active replica, which is no longer there. Assert the exact retry in `ContainedSwitch`.

**F-RP9-02 · low · `src/upms/logged.py`, `disabling`; `src/upms/daemon.py`, `op_backup_config_set`.**
- The exemption covers the whole request. A request that switches the replica off can also change the archive targets or confirm a new recovery key while a scope is contained. §14.5 permits the switch only. The command line never combines them, and the owner must have authenticated.
- By reading. *Shortest repair:* exempt only a request whose targets and keys equal the current ones.

**F-RP9-03 · low · `src/upms/worker.py`, `_embedding_inputs`.**
- Each new copy splits the whole text again. For 10 MiB in one span I measured, with the real tokenizer at a load of about 33:

| Text | First window ready | All windows |
| --- | ---: | ---: |
| Mixed scripts | 6.1 s | 10.9 s |
| JSON | 11.5 s | 16.0 s |
| Short lines | 14.9 s | 20.6 s |
| Headings | 23.9 s | 30.4 s |

- So up to half of each 60 s copy goes into splitting. If the split of a text needs more than 45 s, no window of it is ever embedded. It is tried again and again with `key_deadline`, and the text stays findable by its words only. I saw no text that reaches this here, but a slower or busier host can.
- The report names the cost in general, not this limit. *Shortest repair:* state the limit. A later piece can keep the window offsets, which are not text, between copies.

**F-RP9-04 · low · "all sessions in UTC" is not exact.**
- `src/upms/replica.py`, `Standby.connect`, passes its own `options`, which replaces the time zone from the common builder. `src/upms/daemon.py` (the standby and the `upms_backup` connections) and `src/upms/upgrade.py` do not use the builder.
- I found no arithmetic with days on these sessions, so nothing is wrong today. *Shortest repair:* add the zone there, or say "all core, worker and administrator sessions".

## Answers

**1. Are the named findings repaired at the cause?**
- **F-T1-01 (switch-off while contained): yes** for the first request. Open: the retry (F-RP9-01), which the report does not name.
- **F-T1-02 (embedding before the indexing that a capture held back): yes.** The connection remembers the refusal until the next schedule. The sweep lane is not affected, so its 20% share stays.
- **F-B2-05 (copies of the text outlive their key): yes** for tier A. In a run with a simulated clock and twelve windows of 9 s, the opened copies were gone at 50, 100 and 123 s. Their deadlines were 60, 110 and 160 s. All windows were embedded once.
- **UTC: yes** for the sessions that calculate with days. See F-RP9-04.
- **F-B7-04 with P9: no longer holds for tier A.** The passages at 59 and 61 s now come from two reads, each under its own key lease. One remainder is outside tier A and outside P9: in the exact path, `_seal` clears the text but keeps `fields` after the end of a unit. This should stay open under F-B7-04.

**2. Does it weaken something that held before?** I found no weaker right, deletion, log or answer. The containment exemption is somewhat wide (F-RP9-02). No changed test demands less than before.

**3. Would the new tests fail on their fault?** Yes for the three planted faults I ran, each at the intended assertion:

| Fault | Result |
| --- | --- |
| `p9_stale_copy` | fails, one copy instead of two |
| `p9_short_first_step` | fails, the span is reported as failed |
| `p9_capture_forgotten` | fails, embedding starts too early |

The copy test uses an injected clock and the day test uses a fixed date. I see no dependence on load or on today's date.

**4. Smallest clear change?** Yes. I found no code that can go.

## What I ran

- Passed on the merged tree: `LongSpans`, `SessionZone` and `ContainedSwitch` (7 tests), `QueueOrder` (2), and the renewal test for one megabyte (1).
- Three planted faults, my two probes (retry, lifetime of copies) and the split times above. All with synthetic texts on a shared host.

## Not checked

- `p9_contained_switch`, `p9_repeat_window` and `p9_calendar_day` were not run.
- Tests that need Unix sockets cannot run in my sandbox: the live switch-off with a real standby, and process tests.
- The real embedding model was not run on 10 MiB. The split times use its tokenizer only.
- The corrections F-B3-01 and F-B3-02 belong to T5.
- `daemon.py`, `worker.py`, both README files, `review_mutants.py` and `test_long_text_index_db.py` differ from the hashes in the report, because other pieces were merged. I reviewed the merged files.

I raise no SERIOUS CHALLENGE to a text.

## SHA-256

```text
9093c4f551aa97e7ee1025b42015a8bbc968931776614a13a310603674eff21c  P9.diff
54a8931f4529296c7c6fa9692558fdb864a8286e4da882220056c72ceadd7644  workplans/active/UPMS_Increment_16c_Boost_P9_Report_2026-12-25.md
74a12753568031019b257c66ee54391a2776dd3f67624bb03e510dd1eee28706  src/upms/config.py
9d4b2a28c42a4241b761f78dcc88460e61999883f1a2f544c64e105a08688571  src/upms/daemon.py
5392d809c0cac743d2b037ba4af2822dc4244f81c4a6ed270e6c22a3b7372a46  src/upms/logged.py
34e04341857d8f4191e47b5c1c162581fe5144ae4657c0b74d7411fec4072fde  src/upms/README.md
70a0034c899a7f6ccba55b2d0e1ebbd9383f6238444fe23c16d2e6cea0481da3  src/upms/worker.py
90b40608da88185bf2254928216111bea8ab64681f092ccf533f1b6c92fa66a1  tests/README.md
3148aa39c08422d60513fa2d91bfa10a50f73f30ed02824b55f3ce15694a6863  tests/review_mutants.py
2b4eecdc80965f427c682b4623ff442fe1984cc20ea1ea1b2ab12dfd31e82927  tests/test_backup.py
82fd6e3bebec8deeb528bded42470302d1e20e86d1a0048c1cf5e92469ea0af5  tests/test_daemon.py
55b4691076669f01761f17f184c748cab6e0ac4ccc1bf63a51bad82c8f515c32  tests/test_long_text_index_db.py
```
