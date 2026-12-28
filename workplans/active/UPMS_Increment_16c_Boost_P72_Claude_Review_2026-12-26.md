# P72 · Claude review of the Amendment 21 repair · 26 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F152; `3-merge-src.diff` `3d63797c266442078c11551d078cb9cd4cbfa5122e08f36ec988d9de94c1d50a`. **Verdict: NO-PASS**, two musts. No path was found on which removed text leaves the service.

## Findings

**F-RP72-01 · must · The daemon's own background steps are not holders.** Place: `opening.step`, `deferred_language._outputs`, `label_index.run_once`, `referents.backfill`, `refresh_segments`. They open texts, labels or vectors outside `reading()`. Long redaction, last check paused, real deletion (`background.txt`):

| Pause | Deletion | Then |
| --- | --- | --- |
| before the key | `serving_blocked` after 0.14 s | the text is unwrapped and opened **after** the confirmation |
| text in hand | `serving_blocked` after 0.15 s | the step still holds the text |

Against Amendment 4 point 1: "Register each holder … This applies even without a lease." The confirmation is untrue without a fault. The other four places are from reading. My P67 review missed them. Repair: `reading()` instead of `key_cache.attempt()` there (`variant.diff`); both cuts then answer `barrier_deadline_failed`, with nothing opened.

**F-RP72-02 · must · The watchdog ends a healthy service.** Place: `Daemon._watch_readers`. The limit counts waiting and sleep, even with nothing held:

- An `expand` waited for the commit lock, held 32 s by other work: exit at 30.1 s, with no scope and no key taken. The physical backup holds this lock while it copies all payloads (0.27 ms each here, so 30 s at about 110,000) and while it publishes to the second disk.
- The clock jumped 60 s, as in a suspend, during an `expand`: exit.

A slow client cannot cause it. No text asks for it: "`upmsd` **may** end the process"; "A hung part can delay confirmation for as long as it remains uncleared". The exit cuts off all requests and logs nothing. Repair: delete watchdog, deadline and limits. The key clock still refuses late use, and the removal stays in force and pending.

**F-RP72-03 · limit · A language-tag correction also waits for every reader**, though it withdraws no text. Repair: `removal=False` for that mode, about 3 lines. With F-RP72-01 repaired, `test_Q4_5…` needs it.

**F-RP72-04 · limit · A finished page can take a second right after a barrier.** If the removal touches no record of the page, its hub excerpts go out with no new unwrap (`q3-unseen.txt`; barrier made directly). D4 §15: "a fresh decryption if it needs opened bytes". All rows are allowed. Repair: no reuse once the barrier epoch moved, about 2 lines.

**F-RP72-05 · limit · Three lines have no test.** These faults survive the P72 tests: the watchdog never started, `discard` gone, `clear_frames` gone.

**F-RP72-06 · wish ·** A reader on a fresh attempt still delays the answer.

## The questions

1. My probes: `expand`, `get_history` and the overview refill are closed; the lost reply by P72's own test. Open: F-RP72-01.
2. F-RP72-02.
3. Correct. After a removal the late page has index rows without excerpts, filtered again. The reader counts until `discard`.
4. The variant is 8 lines shorter than P72 (17 added, 25 removed).
5. All nine faults fail as claimed. X9 and purge are sound.
6. No starvation: only readers present at the commit count. With four steady agents, deletions passed at once for reads up to 0.7 s, and at the second try for 2.5 s. The amendment asks for it.

**Variant tests.** Probes, `ReaderRemoval` and `DetectionRace` pass. `test_W93f…` needs a `MagicMock`.

**Seen in the unchanged copy:** `test_F16C6B01_upgrade_keeps…` fails with three errors (`DependentObjectsStillExist`).

## Not examined

Real suspend, real backup, replica, restore, whole modules. Variant: `f62600f548f00bd914072a1dc03ec1e84e18c72a22cec703504a2e0add82dabe`.
