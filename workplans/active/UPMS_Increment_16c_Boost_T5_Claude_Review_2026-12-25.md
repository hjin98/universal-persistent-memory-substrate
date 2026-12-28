# UPMS increment 16c, boost piece T5: review · 25 December 2026

**PASS for X25's `QueueOrder`, by runs. For X25's `QueueProcesses` and for RL-1: no objection by reading, but not run here.** Both need Unix sockets, which the sandbox refuses; they were skipped. Two minor findings, neither blocks.

Reviewer: Claude. Author: Codex. Tests only; no product change. SSDP 7.2.1. This review accepts nothing.

## Findings

**F-RT5-01 · minor · Two X25 assertions demand more than D4 §16.** `tests/test_increment16c8c_db.py`.
- `test_X25_no_embedding_starts_before_the_indexing…` requires `done.result(120)` to be false: the refused pass must report failure. §16 orders the work; it does not say how a pass reports. I built a worker that, after a refusal, asks for the queue once more in the same pass and then reports success. The first `QueueOrder` test, which checks the order, passes with it; this one fails with "True is not false". Shortest repair: drop this one assertion. The assertions on refusals and order carry the finding.
- By reading, the same worker would fail in `QueueProcesses`, where after the capture only the sweep's `e1_segment` may have started and the exit code must be 1. If that is wanted as today's behavior, say so in the comment.

**F-RT5-02 · minor · RL-1 fixes a reason that no text names.** `tests/test_restore_assembly.py` compares the fields with `replacement_standby_required`. D4 lists `replica_unavailable`, not this reason. It is useful to tell the outage from a missing standby, and Sol asked for the exact refusal. Keep it, but mark it as the product's word, or have the text name it.

## Answers

1. **Repaired at the cause?** F-B3-01: yes. The test no longer copies the server's list as its expectation, accepts a pass that ends at the first refusal, and demands real starts, embedding included. The sweep's place is no longer fixed. F-B3-02: yes, by reading. The entry is unresolved, resolution is refused without a decision in the log, then the switch, then the resolution. Provisioning a new standby stays open, and the report says so.
2. **Weaker than before?** In one place, rightly: the process test wanted two refusals and now wants one, since a pass may stop there. An ordinary start during the capture is still caught by the list of starts afterwards.
3. **Do they fail for the right reason?** `t5_drop_embedding`: "no embedding started after capture". `p9_capture_forgotten`: the indexing jobs before the first embedding differ. Both as named. The waits are 60 to 120 s; I see no dependence on the date.
4. **Smallest change?** Yes, apart from F-RT5-01.

## Runs and limits

`QueueOrder` 2 of 2 passed. `QueueProcesses` and `UnresolvedRestoreWithoutStandby` skipped. Two supplied edits and one correct variant of my own. Not run: `t5_wrong_outage` and the author's other probes. **Run the two skipped classes outside the sandbox before relying on them.**

## SHA-256

```
a3f69a06a5a049346e30c28a86cc6fb038ed9bffca24ac7fadd47292272600e1  T5.diff
bb0aa9c072254d308b08fcf28c4722f96b38aa59379007f9a6c7b0c78a0c3da1  UPMS_Increment_16c_Boost_T5_Report_2026-12-25.md
dc15208626f80c159c7c5becc0d3f8b2cd7ed388435ff868be18529b6887f704  tests/test_increment16c8c_db.py (merged)
7216a999b939ab0cd7d79efdc932c09ebcfabdbf307f1f000dff407ee9dee138  tests/test_restore_assembly.py (merged)
4764226b025e3fd4c5a2cbef92bc0212529c465b95198c020483beea6aee07b2  tests/review_mutants.py (merged)
```
