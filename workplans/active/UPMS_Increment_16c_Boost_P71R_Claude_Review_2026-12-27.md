# P71R · Claude review of the long replacement repairs · 27 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F155. Probes: `scratch/rp71r-probes`. **Verdict: PASS.** No must.

## Findings

**F-RP71R-01 · limit · After a restore, a removal can wait for the language identifier.**
Place: `deferred_language.py:223`. The step now registers as a reader of the whole scope until its process has ended. By reading, a removal of any note in that scope waits for it. The largest ordinary step (512 spans) took 1.9 s; its own limit is 55 s. Past the deadline the owner truly gets `barrier_deadline_failed`; a repeat heals it.
Repair: end the identifier's process when a removal waits.

**F-RP71R-02 · wish ·** `lifecycle.py:365` keeps the rows (no text) of a redaction that never commits until another long one is prepared.

## The questions

**1. F-RP71-01 is closed at both places.**

- *Opening worker:* the author's test holds the last check, and the removal's answer waits.
- *`_outputs`:* the author's test uses stand-ins. With the real registration and a paused identifier, the removal waited; in the control it did not.
- *Restore:* `RestoreResolution.prepare`, which the author leaves open, runs under the operation lock. A removal needs that lock too.

**The incremental plan equals a full plan.** Span limit lowered to 3:

| Check | Cases | Plan changed | Result |
| --- | --- | --- | --- |
| `refresh` against `project`, random notes, cuts, changes | 450 | 211 | equal |
| Plan stored by a real `redact`; 30 % without the kept rows | 60 | 24 | equal, also once opened |

Changes: language tags (also two on one span), detected languages, retry times, epochs and, for a waiting source, replayed tags and opening steps. It opened in between in only three cases.

A change that shifts offsets cannot come between: a new text, a second removal of the same range and a tag, sent between plan and commit, each waited and then got `revision_conflict`. After a failed commit and two changed spans, the repeat stored the new languages.

**The first commit stays below 2 s at 10 MiB.** 182,909 spans, no replica, load 19 to 20 on 32 threads:

| Spans changed | Request to answer, s | Commit call, s |
| --- | --- | --- |
| None | 1.24, 1.37, 1.20 | 0.12 |
| One | 1.45, 1.42, 1.35 | 0.29 to 0.31 |

I-5 on the qualified host still decides.

**4. What can go**

- `lifecycle.py:527–533`: without the kept rows, `opening.project(…, None, data["offsets"])` is enough, as for short notes. Six lines fewer, and 10 MiB are no longer decrypted under the commit lock. Tried: 40 random redactions and the 26 tests of `Opening` pass.
- `opening.py:264–271` and `import os`: an early retry when the disk state or payload file changes. The text asks only for a look every 60 s. Not run.

**5. Planted faults.** I planted all nine again; each fails in its named test. `test_p17_redaction_of_many_spans…` went from 8,000 to 4,000 spans, so no test now holds a longer redaction to 2 s.

## Closing statements

**Material findings:** none.
**Realized results:** synthetic notes on disposable PostgreSQL. Not examined: `replacement_for_reissue` beyond reading, the qualified host, timing with a replica, tests that need Unix sockets, whole modules, owner data.
**Variants:** eleven product states: F155, the shorter fallback (chosen by reading, before any run of it) and nine single planted faults. No held-out data.
**D1 and D2:** no judgment here relies on them, so I made no search of my own for recorded tensions.
