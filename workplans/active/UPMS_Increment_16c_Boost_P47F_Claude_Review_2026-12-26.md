# UPMS Increment 16c Boost P47F · Claude review

26 December 2026 · SSDP 7.2.1 · merged tree F99, read against D4 0.85 with Amendment 14 (D-226)

**NO-PASS**, for F-RP47F-01 and F-RP47F-02. The named fault of F-RP47E-01 and the other three findings of that review are repaired. The same rule is still broken for the other kind of reply that it names. I saw no false acknowledgement, second effect or disclosure.

## Findings

- **F-RP47F-01 · must · A dependency refusal can still leave while the fence is open.** Place: `_reply_errors` in `logged.py`. It reads the row once, as `_retry_pending` did, and its reply is accounted without the new check. §14.2: "hold provisional **and lower-priority dependency replies** while either fence remains open". The gap is older than P47F. My P47E review named only `pending`; I missed this one there.
  - To see it: a correction with an older send under way; a retry with the same ID that is queued before the first call is admitted; one key-service failure that ends the first call. The queued retry then commits the barrier. The first call got `payload_unavailable` with `reason: kms` and the pending pair in 10 of 10 trials, each accounted after the commit with the send still `sending`. The commit was not held in these trials. I did hold the admission for 0.2 s, so that the retry was queued; the rate in service is not measured. With the commit held as well, the result was the same.
  - For the user: the reply hides that older text is still being sent, and a retry gets `barrier_deadline_failed`.
  - Repair: attach the same check to this refusal. On a copy, with one helper for both places, all 10 trials and the held one gave `barrier_deadline_failed`.
- **F-RP47F-02 · must · The disable's payload error leaves out that the disable is done.** Place: `op_backup_config_set` in `daemon.py`, the call of `retry_replica` after `run`. §14.2: "A decided-result delivery refusal instead carries `result_available:false`, the authorized request ID and the independently proved outcome when disclosable". The reply is only `payload_unavailable` with `reason: payload_io`, although the row says `committed` and the decision is in the log. The new test `test_BK6_disable_reports_payload_recovery_io_as_payload_unavailable` demands the short form.
  - To see it: I called the operation with a stand-in for a replica in its startup pass and a typed payload error. A repeat of the request returned the stored result.
  - For the user: an owner who disables a lost replica cannot tell from the reply that it is disabled.
  - Repair: move the startup pass into `finish=` of the same `run`. `_reply_errors` then adds the three fields. On a copy the reply had exactly these. Correct the test.
- **F-RP47F-03 · wish · The wait inside `_refusal` is not needed.** `RetryReply` can carry nothing, and `_refusal` need not catch it. The dispatcher selects the reply again anyway, and there the committed row leads to the same fence with the same deadline. On the copy I removed the closure and the `except release.RetryReply` branch. The piece's own race test, the authority test and the child's test passed. The copy with this and both repairs is in the scratch folder as `rp47f/fix.diff`.
- **F-RP47F-04 · wish · A repeated reissue reads and checks the whole log twice.** `resolve` calls `_reissue_entry` before the locks and `_deliver_reissue` calls it again under them. The report names the timing on large logs as open. A lookup of the child's row by its request reference would avoid the first pass once the child has committed.

## Answers

- **Earlier findings.**
  - F-RP47E-01, `pending`: repaired. The run without holds (12 trials) now gives `barrier_deadline_failed` 12 times; before, 4 were a late `pending`. The rest of the rule is F-01 above.
  - F-RP47E-02: repaired. With both locks held elsewhere the retry answered in 0.03 s (6.09 s before, with the operations' lock held).
  - F-RP47E-03: repaired for both owner controls. A failed accounting gives only `release_unavailable`.
  - F-RP47E-04: both lines have a test now. By reading, each would fail without its line; I did not run those faults.
- **New replies elsewhere.**
  - Retry across a barrier: selected again at most once, since the second look finds the row. No loop.
  - Child of a restore: the right codes with free locks, held locks, after clearance and on a plain repeat.
  - Owner controls: a failed reauthentication stays outside the accounting, as before. With the standby lost, their refusals are now `release_unavailable`; that is §13.1.
  - Payload error of a disable: F-02. The background loop and the start handle the new typed error as they handled the raw one (by reading).
- **Size.** F-03 names what can go. My copy, with both repairs in it, replaces 23 product lines by 18.
- **Merge into F99.** Whole for the product: every added line is there, and the piece's product diff reverses cleanly on all six files. In `tests/review_mutants.py` one hunk no longer reverses because of its neighbours, but all its added lines are there. I had no copy of F97 to compare the other pieces' changes with.

## What I examined

Read: the product and test diffs in full, the dispatcher, the accounting and the payload wrapper. I produced and reviewed realized results. On F99: `HeldDecision` with the child's test (8 passed), `tests.test_contained_restore_db` (8 passed), and four measurements (retry without holds, dependency refusal, child behind two locks, disable). On one copy with the repairs: the same 8 tests and two of the measurements.

Not run: the replica tests, since this sandbox has no Unix sockets. So the native standby cuts and the native disable rest on reading and on the author's logs. I also did not run the author's faults, or the outage permutations that the report leaves open.

One product state was judged. The one repaired copy was made to test the repairs; nothing was selected among variants. I relied on no D1 or D2 authority and searched no tensions there.

## Hashes (SHA-256)

- `P47F.diff` `510103673826bc7f83dc6f2fa97228def00522015f4c9472c371a7cc4c54b92f`
- `UPMS_Increment_16c_Boost_P47F_Report_2026-12-26.md` `47bc40a59d93b8082805a0596a54adbd7b9d1c186a65c3da7be84e700a4baaf4`
- `daemon.py` `e38654cb0a7b27427f04a6f1d2df44a0ac9fe61fedcafc983988e5983c900aef`
- `delivery.py` `e79163469f867b633a1ac6549cc05f7a4b0f2a47f5391edb5180b7b7614a75c5`
- `logged.py` `6a2ef3f3d4b4d0ea6ad250abb340087328bf511a1ba3994eb424471ad74d04dc`
- `purge.py` `9c340f76568a60e0687ea80619885d79a9ca00d21ac2dd2353f67b97500bc8b1`
- `release.py` `43e297006ad805fc4bec1dd133a448a7a65baffc50da04037ec9145c0d3d4d3e`
- `restore.py` `d78dab7a95905688046f2d7170dc4b6a9a0c8026c1a8af16e2923ed79cf7d987`
- `review_mutants.py` `a536990d41eeb1333974a8c112d19c9806c22e1828110b8848dc39dc7cd96c7c`
- `test_increment16c5_round1.py` `cbd96f4f1fe8b396dd5ed09fa223c22d03f28647a32adc22328fa6b8d4a0021d`
- `test_p47.py` `6b7b7987786857f30251aefdf2601e74024258ab42c92cfbb37b6081c88b3c6c`
- `test_replica.py` `f71b42465e1462e6d55257c335fa2711e56c7aef9c96719ff1b964895c41be88`
