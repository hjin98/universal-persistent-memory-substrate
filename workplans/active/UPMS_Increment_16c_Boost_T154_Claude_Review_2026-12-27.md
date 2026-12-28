# T154 · Claude review of the test repairs · 27 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F156. Probes and results: `scratch/rt154-probes`. **Verdict: NO-PASS**, two musts. I found no product defect.

## Findings

**F-RT154-01 · must · No test proves that `upmsd` opens a waiting replacement.**
`test_opening.py`: `test_W93f_a_blocked_note_does_not_delay_the_next_probe` ran the daemon's own loop. Its successor calls `opening.poll` directly, and every other test calls `opening.step`. If `Daemon._open_replacements` never polls, all of `test_opening` passes. The old test caught this on F153. Amendment 18 §12.5: "`upmsd` writes the span rows from the plan"; W-93 (d).
Repair: `OpeningThread` in `test_rt154.py`, 10 lines. It catches the fault.

**F-RT154-02 · must · T154 took the bite out of two checks in `test_BK10_reissued_redaction_uses_child_deadline_during_held_append`.**
An unreadable original entry now always gives the log refusal. Three later checks still hide it, so they pass whatever the fence does:

| Fault in `_reissued_fence` | F153 | F156 | Repaired test |
| --- | --- | --- | --- |
| The deadline refusal, though the send has ended | caught | passes | caught |
| The new request is sought only in the sealed result | caught | passes | caught |

Other tests fail on both only through errors in their stand-ins.
Repair: keep the original readable in these checks (`NEW` in `own.py`, three lines).

**F-RT154-03 · limit · `p47e_resumed_child_waits_for_decision` survives its only named test**, on F153 too. `test_C18_37_…` fails only because its cut is not reached. `Resumed` in `test_rt154.py` catches it.

**F-RT154-04 · limit · The turned BK-10 answer needs a line in the gap list.** Amendment 14 allows it: "Authorization and post-restore admission still come first." Row 3 of the text gaps and P57 still call the log refusal wrong for the same case.

**F-RT154-05 · limit · Three looser checks without a sentence.**
- `test_p55c_U11`: `outcomes` may now be missing in every case. Require it in "changed" and "withdrawn", where it is present.
- `structure_size`: the 500-token cap now also averages over scope identities. The mean is 498.9 and an identity moves a page by four, so a page over 500 can pass.
- `test_p17_redaction_of_many_spans…`: 8,000 spans became 4,000. No test now times a redaction that waits to open; I-5 asks for it.

**F-RT154-06 · wish.** `p57_database_fault_stays_raw` names a test that cannot see it; `test_W68_a_reissue_that_the_database_stops…` catches it. `p69r_key_time_at_fit_only` survives, as P55E reported.

## Answers

1. **T154.** Of 34 faults that name a changed test, 32 were caught (exceptions: -03, -06). Both dropped faults were redundant. One was an identical edit. The other is hidden by a second check of the fence; with both checks removed, the test fails.
2. **Since F153.** The cut page in `test_hidden_changes.py` is allowed by "Use the same public outcome for all caps" (Amendment 16). `test_index.py` and `test_increment16c7_db.py` are no weaker. Of 58 further faults, 57 were caught.

**Not run:** `Processes` (Unix sockets), whole modules, and the faults of `test_p65`, `test_deletion`, `test_replica`, `test_daemon` and the other changed tests; I read those changes.
