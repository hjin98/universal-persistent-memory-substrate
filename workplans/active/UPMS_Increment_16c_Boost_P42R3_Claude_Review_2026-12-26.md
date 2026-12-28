# P42R3 second copy: statement and checks under steady work: Claude review · NO-PASS

SSDP 7.2.1 · Reviewer: a Claude agent. Code and tests: Codex. The merged tree was reviewed, with the diff of the piece against F71. Measure: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13, and the protection statement of core §12.7 as the P42R2 review quotes it.

The check itself is now right: it counts under steady work, and no run was found in which a copy survives and its deletion is reported complete. One thing must change. While the task runs, a healthy second copy is often stated as `none`, because each new check hides the earlier one from a reader with an older time. The repair is two small moves and was tried.

## Findings

**F-RP42R3-01 · must · With a healthy second copy, archives often record `none`, and a session start sometimes shows a false warning.** `daemon.py`, `Instance.protection` (`ended <= at`, `position <= head`); `archive.py`, `_build` (`protection_view(snap, now=cut_at)`); `overview.py`, `backup_warning` (`now=page.when`).
- *What goes wrong:* only the newest check is kept. An archive fixes its cut, then dumps the database and reads all texts, and only then asks for the protection at the cut. If a check ended in between, it is newer than the cut and is dropped, and nothing older is left. The manifest then says "everything" would be lost, with the warning `no_verified_off_machine_copy`. A session start has the same gap between the start of the request and the question.
- *How known:* a probe on the real store, database and archive builder, with the task's real rhythm. The standby, log copy and second key store were simulated as healthy. All checks succeeded. **4 of 8 archives said `none`**; the question came about 2 s after the cut. **1 of 187 overviews carried the false warning.** Larger data makes the archive's gap longer. The tests miss it because no fixture runs the task beside an archive.
- *Against:* BK-6: the warning is absent for "mode `replica`, healthy, with archives disabled", and each statement matches its row. No sentence found in D4 asks for the statement in the manifest, but what is recorded there must be true.
- *Repair:* in `_build`, ask for the protection directly after the cut is read, before the dumps. In `backup_warning`, pass the present time instead of `page.when`. With both, in a copy: 8 of 8 archives `replica`, 0 warnings in 195 overviews (against 1 in 187, too few to prove this half by count; the cause is plain from the code). Add a test that completes a check at the hook `archive.after_snapshot`.

**F-RP42R3-02 · should · In an outage, `upms status` now waits for the commit lock.** `daemon.py`, `Instance.protection`, `with self.committer._commit_lock` in the branch for a failed live check.
- *What goes wrong:* a commit that waits for the lost standby holds this lock for up to some seconds, and several can queue. Status and backup status wait behind them, exactly when the owner asks what is wrong. F71 took no lock here.
- *How known:* a probe held the lock for 3 s. Status took 0.00 s with a healthy core and 3.00 s with a failed one.
- *Repair:* guard `_mirror_seen` with its own small lock, held only for the compare and the assignment, here and in `observe`.

**F-RP42R3-03 · should · One log entry on its way ends the claim.** `replica.py`, `locally_ready` (`frontier[2] >= frontier[0]`), used by `protection` and by `status` without `through`.
- *What goes wrong:* between the local write of an entry and the answer of the log copy, the healthy replica counts as not ready. A session start or archive at that moment shows `none`. A status call at that moment also deletes the observation, so every surface says `none` until the next complete check (seconds, longer with many texts). Only operations that write the log do this, such as corrections, deletions and configuration, not captures.
- *How known:* from the code; not measured. The report names it as intended ("an unsent ... log suppress it"). That is right for a queue left by an outage, not for an entry in flight, which nobody has been told is saved.
- *Repair:* let only a failed send or a failed check end the claim. The task sends the queue at the start of each pass, so an outage is found there. At the least, a status call must not delete the observation for this reason.

**F-RP42R3-04 · limit · A hanging check leaves the claim standing.** If the second store hangs instead of failing, the pass does not end, and session start and archives go on saying `replica`. Status shows the time of the last check; the session start shows none, since it has no line. The texts allow a statement from the last verified success, so this is a limit to name in the report.

**F-RP42R3-05 · limit · One text that cannot be published delays the others.** `daemon.py`, `_publish_payloads`: after a round with something left, the task waits 30 s and ignores the wake-up. A text queued meanwhile waits too, and an archive in that time can fail on it. *Repair:* publish newly queued texts at the wake-up, and pause only the failed ones. This can go with the open F-RP42R2-03.

## Question a: the statement

What ends the evidence:

| Event | Ended by | Seen on |
| --- | --- | --- |
| Disable, re-enable | generation and disable position | all |
| Failed or incomplete check, any exception | `observe(False)` or no observation | all |
| Failed live check of the core | the status call deletes the claim | all afterwards |
| Start-up, replay, configuration, key store, log conflict | `locally_ready` | all |
| Unsettled or unsent log | `locally_ready` (too wide, -03) | all |
| Second store lost between checks | the next check | all, after it |

- *Can a surface say `replica` in an outage?* Yes, until the next check fails: about a second plus the length of a pass, or for as long as a pass hangs (-04). Status checks the core live, but not the payload store. This follows "last verified success".
- *Does it return?* Yes, with the next complete check. After a log conflict the task stops, and it stays `none` until the owner acts; that is right.
- *Is a time shown?* In status, backup status and the manifest, in the text and in `replica_observation`. A session start with a healthy replica has no line and so no time, as BK-6 asks.

## Question b: a check under steady work

- **Commits after its start:** not proved by the check, and not claimed. A commit is acknowledged only after the standby confirms it and both stores have the text.
- **A purge meanwhile:** a deletion purged after position H is left out of the residue look and of the exits, and the next check takes it. A deletion purged at or before H whose last step ends during the walk gets its own look at the files before its exit is recorded.
- **A text whose reference disappears:** excused only if a fresh read finds it no longer live. A live text that is missing fails the check.
- **A disabled copy:** a deletion exits only with `purged_position` at or before H, no file, staged copy or temporary for its units, and the same window and generation under the commit lock. If the marker is recorded first, units from before the disable, or from before H + 1, stay listed. H + 1 is the more careful bound: it is earlier than the old value, and what is created from there on is confirmed by the standby.
- **A surviving copy with a complete deletion:** none found, by reading these ways: purge before, during and after the check; disable during the walk, before the lock and before the record; marker first and exit later; key retirement (`_disabled_standby_hold`).
- **The comparisons in `replica.py`:** enough. The standby is a physical copy, so a later position includes H, and at the same position the commit time must agree too. In the log, each entry holds the digest of the one before it, so equal digests at the sampled and at the last remote position mean equal prefixes. The local log is read after the remote one, so a longer remote log is a real fault.

## Question c: the purge in batches

- The generation and the disable position are checked under the lock for each batch.
- A unit cannot become live again: a tombstone stays, a replacement has a new identity, and deletions still in progress are left out of the list.
- No unit is skipped for good: the skip uses the same look as the check, so what is skipped is what the check would call clean. But an input error at one unit ends the pass, and the later batches wait until it is repaired. The claim is then `none`, so it is not hidden.

## The four general questions

1. F-RP42R2-01 is repaired for status and backup status, not fully for session start and archives (-01, -03). -02 and -04 are repaired at the cause. -05 is repaired, with the limit -05 here. -06 is answered in the report. -03 and F-B39-06, -08 are named as open.
2. Weakened: the answer time of status in an outage (-02). No weakening found in rights, deletion, content-free logs or restore. The changed BK-6 assertions now ask what the text asks. `test_p42r_the_status_shows_...` still fixes that an earlier `now` finds no observation; that is right for a cut, and it is the reason for -01.
3. Four mutants were run and each failed on the intended assertion, for the right reason. The new tests use fixed positions and simulated parts and do not depend on the date or on load. No test covers -01 or -02.
4. The change is small. Can go: the second `_mirror_seen = None` in `_retry_replica` serves only a refused admission and could say so; `pending` in the log fixture of the core test is no longer read.

## Limits of this review

- **Run:** the 17 selected tests of `test_deletion`, `test_session_capture` and the continuity logic of `test_replica` (all passed); three probes, two of them again on a copy with the repair; four mutants. At most two test processes at once, on a busy machine, so the times are upper values.
- **Not run:** the replica tests with a real standby and log endpoint, because the sandbox allows no Unix sockets. For these the author's logs are cited in the report and were not read here.
- **Not checked:** a real second machine, key store or log fault; power loss; scale; the remote archive rotation test; the rest of the mutant catalogue.
- D1 and D2 were not relied on. No SERIOUS CHALLENGE is raised.
- The probe is `scratch/p/probe_rp42r3.py`.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P42R3.diff` | `18d61dc91572894191ca11af418dc7b00d72d4c3c40ba1f7534e9e7bd8367338` |
| `scratch/p/probe_rp42r3.py` | `837b48ba3ca2681b6137c853846281a86516a9434d0f3a05d2462564b422d11c` |
| `workplans/active/UPMS_Increment_16c_Boost_P42R3_Report_2026-12-26.md` | `e7aea943e9f1141e9ccf07ffa24535ff9a886c0b0a1ca09871a18bd691dc12db` |
| `src/upms/README.md` | `80fb6b555dcc69bc7c7e84a778e63604763de48b9cb4e022d9a4e5c18651c491` |
| `src/upms/archive.py` | `bb5060aa5c0fb21a50a3240bbeed4c9a0a55ff9900b76ead88e73f1e1ee706b9` |
| `src/upms/backup.py` | `940f5e95ba25767f161799719047bf69ac29a7a28ec9e7b4aa96015d03fab7ee` |
| `src/upms/daemon.py` | `e0c6199c4c8749d8c18c2eadd97fd68f8f1c7ba622665626a2bcee3a9b9a7a68` |
| `src/upms/lifecycle.py` | `035c527898d8ffe7b15e78eb961f7a0b26e5134578417ce4f8df6ac1151e2474` |
| `src/upms/mirror.py` | `3895313d1d5fb286511e2b2762da954b5ce2052efb9a5999552e02616d5cc90b` |
| `src/upms/purge.py` | `1530e1bb1c0c55f1167c4671a2f064b8a74b875fe964ab6bc2a5469150b9e255` |
| `src/upms/replica.py` | `5d5e56d7e1de07b19093b42d405953a0e764f54db98575acb900b56923a7e479` |
| `tests/review_mutants.py` | `09fbba7d6d05dff16a2a076b49cdc150a747cd1c480920db048355853353b8b1` |
| `tests/test_deletion.py` | `fdbb5dfb69b3a9feeade1938c8adf74ac76e811e625dcaf08945d35a08e830dc` |
| `tests/test_replica.py` | `bfa3a4979b25927d4e4970f056a235f418a6f05bd96cce670b9e88c849da80b6` |
| `tests/test_session_capture.py` | `724173df2f61cc4db14d8b89c9edc6ce1da29e72b129686da9aa2c66bcf0414d` |

README and review_mutants differ from the report of the piece, because P46 was joined.
