# P42R4 protection during checks: Claude review · PASS, with one repair due

SSDP 7.2.1 · Reviewer: a Claude agent. Code and tests: Codex. The merged tree was reviewed, with the diff of the piece against F72. Measure: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13.

The findings of the P42R3 review are repaired. The history has one gap that the earlier code did not have: when the clock of the computer goes back. It is rare and short, but it errs on the unsafe side, and the repair is three lines.

## Findings

**F-RP42R4-01 · should · After the clock goes back, an outage stays hidden for as long as the step.** `daemon.py`, `Instance._record_mirror` (`max(last or at, at)`, and the return on `last > failed_at`) and `Instance.protection` (`when <= at`).
- *What goes wrong:* the end of the claim is entered at the time of the last entry, which now lies in the future, or, from a status call, not at all. A reader with the present time skips it and finds an older successful check. Status, session start and archives say `replica` although the second copy is lost, until the clock has passed the old time again. Status then even contradicts its own live check. After a wrong clock is corrected by an hour, this lasts an hour. P42R3 answered `none` here.
- *How known:* a probe with the clock set back by 1.5 s and the core lost: status `replica`, session start `replica`. Without the step, both `none`.
- *Against:* D4 §14.5, "the replica counts only while it is synchronized".
- *Repair:* in `_record_mirror`, read the time first. If the last entry is later than it, clear the history, then go on as now, and enter the time without `max`. Tried in a copy: both `none`; the 14 selected tests of `test_deletion` pass. An outage entered before the step still shows only with the next check, about a second later. Add a test with a clock that goes back.

**F-RP42R4-02 · limit · `replica_core` can say `core_synchronized` while entries wait since an outage.** `replica.py`, `status` compares only what was acknowledged. When the log copy is reachable again and the queue is not yet sent, this field is already good. The statement itself stays `none` until a full check, which sends the queue first. From the code. Name it in README I-162, or show the number of waiting entries.

## Question a: the history

- **The probe again**, with the names adapted: 8 of 8 archives `replica` (before: 4 of 8), 0 false warnings in 222 overviews (before: 1 in 187, too few to compare), status 0.00 s while the commit lock is held (before: 3.00 s).
- **The right check for an earlier reader:** yes. The search goes back from the newest entry and takes the first one at or before the reader's time. It passes over a successful check only if that check is beyond the reader's position. It never passes over an end or an incomplete check within the reader's time, so no older success is taken across an outage. The exception is -01.
- **Length:** two hours, as long as an archive may hold its cut, and one entry before that. At one check a second this is about 7,200 small entries.
- An archive whose cut lies before an outage still says `replica`. That is right: it states the protection at the cut.

## Question b: the ends

Ends are written by: any exception in a check, a refused admission, an incomplete check, a check without an active replica, a failed live status, and every exception while an entry is sent.

- **A failed send without an exception:** none found. Every way out of the send without an answer raises. If the copy later loses what it acknowledged, the next check reads the copy and fails.
- **A process that stops between send and answer:** the history is only in memory. The next start begins without a claim, and the first check must succeed.
- **A check that was running at the failure:** it cannot restore the claim, not even the first one, because its start is compared with the time of the last end. The next check can.
- **A log error before the send** (a broken local chain) writes no end itself. The next check meets the same error and does.
- **A commit refused because the standby or the payload store is lost** writes no end either. The next check does, as in P42R3. Until then the last success stands, as core §12.7 allows. A check that hangs stays the named limit.

## Question c: what the claim proves about an entry on its way

Nothing, and it need not. The claim is that nothing *acknowledged* would be lost. D4 §14.2 withholds the answer until the log copy has the entry, and `LoggedOperations` sends the queue before it answers. The check proves that the copy holds at least the acknowledged entries, and that everything it holds equals the local log: each entry contains the digest of the one before it, so the comparison of the last one covers all. An entry whose local write is uncertain still suspends the claim.

## Question d: the merge with P45

Yes, a deletion still waits for both. `Controller._completion` gives the state of the work areas to `deletion.copy_state`, which keeps the state while work remains **or** any listed copy may exist, and the list still contains `secondary_copies`. Both are read again inside the transaction. A change of the backup configuration in between, such as a disable, is noticed by the generation and defers the completion. `resynchronized` is unchanged from P42R3, with its bound at the checked position, and it changes surfaces only, not the state. The spool lock and the two catalogue passes, which `_retire` took itself, are now taken in `backup_work.custody`. Keys are destroyed only if the work areas are clear and the second copy no longer holds them. P45 itself was not reviewed here.

## The general questions

1. F-RP42R3-01, -02, -03 and -05 are repaired at the cause; -04 is named in the report.
2. Weakened: only -01. The changed test for an earlier reader now asks for more, not less.
3. The new tests fail for their fault. Two mutants were run, and each failed on the intended assertion. The tests use fixed or simulated times; none sets the clock back.
4. The change is small. The `_record_mirror()` in the daemon's loop serves only a refused admission; otherwise it repeats the end already written.

## Limits

- **Run:** 20 selected tests (passed), four probes, two mutants, one trial of the repair. An application restart ended a first run; everything counted here is from the second one.
- **Simulated:** the standby, the log copy and the second key store in the probes. **Not run:** the replica tests with a real standby and log endpoint, including the new archive and in-flight tests, because the sandbox allows no Unix sockets. The author reports them as passed; the logs were not read.
- **Not checked:** real faults, power loss, scale, the rest of the catalogue. D1 and D2 were not relied on. No SERIOUS CHALLENGE is raised.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P42R4.diff` | `55f34d332ab525bc688a046defee3887d9e8f0f6b9ded0ed84bf6ace489fb6c7` |
| `scratch/p/probe_rp42r4.py` | `75b542ee950bbb33c84d1aac9e3aed8a56c612ccdfdcbad8e84369292806e60b` |
| `workplans/active/UPMS_Increment_16c_Boost_P42R4_Report_2026-12-26.md` | `19014781a49ae40ac905a358d3d1f8e3b5733523cd75de70f16dd62e1dac4ff6` |
| `src/upms/README.md` | `9d0dd4fed0f0d7e4ebcfc6989a5147795a6bc159063a6887adb9e4deb36e4cc4` |
| `src/upms/daemon.py` | `5ed55cde1602d08e6637725b6c2884de776301cdb7f383629aaecc2d602a6062` |
| `src/upms/lifecycle.py` | `f8a67fbb59a8a94f27dfa8eb3c94889e59bca5d7e12da35b5bb62add74d6317c` |
| `src/upms/logged.py` | `5adafecfe2fb9fb44925629484ef02b55b6a63e8e311b6097bb3630dee0a243c` |
| `src/upms/purge.py` | `eb53f1e3aa4c429b7ea5daba5fe8bf503296769362569e44a5127d299d6ec7e7` |
| `src/upms/recovery_log.py` | `f370ade6cfaad060391d69191f0d841097352d4ac79a81bf913913407b937b19` |
| `src/upms/replica.py` | `edb00f2d5bbd15235c6789c426ee65b0baf6a664e93d5b348f4b470cf5635e2f` |
| `tests/review_mutants.py` | `ce1cd2a3326b53a5852767cf1a7f3de5c18c7c573cd57e7ff6987c58ce346b3a` |
| `tests/test_deletion.py` | `68bdae55be754a522770adc802609df4cb75ecf40a19868ecec2f62f9060e4be` |
| `tests/test_replica.py` | `fab34b3341989d993b88e833f5daaf28db9081e2be8a712112fa0d563e3c6e28` |
| `tests/test_session_capture.py` | `4c0b664123dd7732f4bb075ee353c8eca03bc908809b5c40c0e92120cc1a458a` |
