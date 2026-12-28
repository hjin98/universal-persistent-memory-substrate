# P66R · Claude review of the outage answers and of the join · 26 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F154. **Verdict: NO-PASS**, two musts. Each has a repair of a few lines, which I tried.

## Findings

**F-RP66R-01 · must · A note that was saved is answered "refused" when one session ends in its accounting.**
Place: `daemon.py:1652` (`_capture_ack`) and `daemon.py:1705` (`_coordinate`). Both call `delivery.acknowledge` directly, not `_acknowledge`. The allowance lookup in it opens its own session, so a loss there escapes to the dispatcher.

`Accounting` in `scratch/rp66r-probes/test_answers.py` ends that one session after the write has committed:

| Operation | F154 | With the repair |
| --- | --- | --- |
| `save_note` | envelope `refused`, `payload_unavailable{reason: database}`; the same request then shows the note as `replayed` | `release_unavailable` |
| `correct` (goes through `_acknowledge`) | `release_unavailable` | the same |

Against §13.1: "the caller gets `release_unavailable` and nothing else". F-B65-03 is therefore still open for `save_note`, `save_checkpoint`, `add_rendering`, `record_coordination` and `close_coordination`. I ran only `save_note`; the others share the two lines.
Repair: call `self._acknowledge(…)` at both places and drop `home_scope`.

**F-RP66R-02 · must · A correction or redaction whose replacement still waits to open skips the check of current rights.**
Place: `delivery.py:564–567`. With `opening_ref`, `acknowledge` returns the answer of `_opening_answer` and never runs `validate`. `_lifecycle` passes both. This is a fault of the join.

`Withdrawn` in the same file takes the session's right to write, and leaves its right to read, between the commit and the accounting:

| Redaction | F154 | With the repair |
| --- | --- | --- |
| replacement complete | `forbidden` | `forbidden` |
| replacement waits | the full result with `control_id`, `revision_id` and status; a repeat gets `forbidden` | `forbidden` |

Against §14.2: "Apply current authorization and the post-restore admission gate before disclosing any phase or result." F-B65-05 is therefore still open here. No removed text is shown.
Repair: hand `validate` to `_opening_answer` and call it at the end of `current(txn)`.

**F-RP66R-03 · limit · No test and no planted fault covers either place.** `p66r_permission_reply_outlives_manage` and `p66r_account_scope_reports_an_outage` plant their faults only in the path of the owner's controls. Add the two probes above as tests.

## The questions

1. **Closed?** F-B65-01, -02, -04, -06, -08 and -10 read as closed. F-B65-03 and -05 are closed except as above. F-B65-07 stays with the owner of the text, and F-B65-09 with P65B. I found no reply that names a wrong cause apart from F-RP66R-01.
2. **What can go?** Only the repeated `home_scope=self._home_scope()` at `daemon.py:1653` and `1706`, with the first repair. I found no second mechanism. The `reissue` argument (`daemon.py:911, 916, 928–929`) and the split of `_held` (`logged.py:561–568`) look removable, but each carries a case of its own.
3. **One fault.** After one lost session the service goes on and a repeat gives the true result. Only the first answer is wrong, in F-RP66R-01.
4. **The join.** `_acknowledge`, `_acknowledged`, `_refusal`, `_outage_refusal` and `_logged_control` agree with each other. The repeat through `RetryReply` ends. The mistakes are F-RP66R-01 (two callers not moved) and F-RP66R-02 (`_lifecycle`).
5. **Planted faults.** I planted five of the thirteen again. Four fail in their named test and for the stated reason. The fifth, `p66r_a_page_renews_replica_credit`, was skipped here, because its test needs Unix sockets.

## Closing statements

**Material findings:** F-RP66R-01 and -02.
**Realized results:** I ran synthetic requests on disposable PostgreSQL. I did not examine: tests that need Unix sockets, whole modules, the P65 table, live providers, owner data.
**Variants:** seven product states: F154, F154 with both repairs together, and five single planted faults. The repairs were made after I had seen the failures. I chose them by the sentences quoted, and the faults to cover the authority, accounting, greeting and grace paths. No held-out data.
**D1 and D2:** no judgment here relies on them, so I made no search of my own for recorded tensions.
