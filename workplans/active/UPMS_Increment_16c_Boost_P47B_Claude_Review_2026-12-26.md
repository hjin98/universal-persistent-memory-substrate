# UPMS Increment 16c Boost P47B with P47C · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Code and tests: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with their ratified amendments, chiefly Amendment 14, draft 11 (D-226).

**NO-PASS.** One must, three shoulds, six limits. The cancellation time, the held append, the reply fields and the marker held in what I read and ran. The proof that a deletion may pass an open tag is wrong when two tags are open.

## Findings

### F-RP47B-01 · must · Two open tags together let a deletion skip its waiting time

Place: `deletion.py`, `tag_can_change_confirmation`, last line; `logged.py`, `_resolve_before`, which asks it for one tag at a time.

A scope holds D, X and Y. The owner confirms the deletion of D alone. With the key service out, a tag on X and a tag on Y are logged first and stay open. For the tag on X the proof finds that Y remains; for the tag on Y, that X remains. Both pass. Together they leave nothing readable, so D is the last record and its deletion counts as one of a whole scope (§12.6): a new preview and one hour of waiting, in which it can be cancelled.

| Same steps | Reply to the confirmation | D |
| --- | --- | --- |
| Key service working | `preview_changed` | not deleted |
| Key service out | `committed`, `requested` | blocked at once, stored with `bulk = false`; afterwards nothing in the scope is readable |

The same happens through the resolver after the log copy returns (`_resolve_live`). §14.2 says that an earlier change that can alter the effects or the schedule goes first. A barrier is never lifted, so the lost hour cannot be given back. With one tag on the only other record the proof works.

Shortest repair: give the proof all open tags that precede the barrier, and leave all their targets out in `_remains`. Test it with two tags. See answer b for a smaller rule.

### F-RP47B-02 · should · A refused turn capture arrives as a result

Place: `daemon.py`, `op_capture_turn`. When the mirror or standby is out, the adapter now gets `{"id", "result": {"envelope": …}}` with the error inside. A saved turn is also a `result`, and every other refusal of this operation is an `error`. The product's own `client.py` raises only on `error`; it would return this refusal as a normal answer. An adapter built on it can take the turn as saved and drop it. §8.2 asks for no saved acknowledgement. The adapter is not in the tree, so nothing is lost today. The new test fixes the wrong form in place.

Shortest repair: pass `bare=True`, as the owner's controls do. It is counted all the same.

### F-RP47B-03 · should · Other unrelated changes still hold every deletion (rest of F-RP47-01)

I ran two more cases with the key service out: a permission revision with unchanged entries, and the retraction of another record that is no target or effect. Both stay open, and the later deletion waits with its target readable. By reading, `scope_config`, redactions and an earlier barrier that itself waits do the same. §14.2 allows the wait **only if** the earlier change can alter the deletion. The builder says so openly and waits where it has no proof. That errs on the safe side for authority, but not for the person who wants the text gone.

Repair: the rule in answer b, or a D4 reading that lets named kinds wait.

### F-RP47B-04 · should · Any disk error in the step is called a log failure (`OSError not raised`)

Place: `logged.py`, end of `_run`: `_log_answers` now encloses all of `_resolve`, also the change itself. I injected a disk error into the storing of a corrected text while the log was healthy. The reply was `recovery_log_unavailable` with the pending pair. §14.2 asks for the step that is blocked. The main payload path converts its own errors first, so few real errors get here.

This is the cause of the failure of `test_RL1_disabled_replica_binding_propagates_startup_kms_failure`. **The product is wrong, though mildly; the test need not change.** No text asks for a raw `OSError`, but the test injects a fault that is not one of the log, and the product names the log.

Shortest repair: leave `_resolve_before` in the wrapper and move `return self._resolve(…)` out. The appends in `_decide` and `_after_commit` have their own. I tried this on a copy: the disk error came out as itself, `test_logged` passed (27), and two of the 34 tests of `test_p47` failed, because they replace `_decide` and with it its wrapper. They should fail the log append instead. I could not run the replica test itself here. An error that then leaves raw is as before P47B; a typed reply for it is another matter.

### Limits

- **F-RP47B-05 · Parts of the tag proof have no test.** I removed the `_remains` line and, separately, the rule on renderings. The 12 ordering tests passed both times. The listed mutants only make the proof always or never wait.
- **F-RP47B-06 · A backup without a usable result key is tried every 15 seconds.** By reading: the check now refuses before anything is recorded, and `archive_ops.tick` sets its pause only for `disk_reserve` and `restore_unresolved`. It writes a log line each time. In my run with a replaced key the owner saw no `last_attempt_failed`. That the attempt has no record follows from the text; the missing pause does not. Set the pause for `payload_unavailable` too.
- **F-RP47B-07 · An old open cancellation can close the service.** By reading: an entry without `admitted_at` raises `recovery_log_unavailable`, so it is never decided, and later changes and a start wait for it. The report names it as an owner's decision but not that a start fails. I found no check of the upgrade source for it. It needs an instance that has such an entry.
- **F-RP47B-08 · A start can still be blocked by a lost key.** After admission, as the report says. It also holds for ordinary changes: with the scope key missing, a permission change was logged and stayed open. That is older than this piece.
- **F-RP47B-09 · Repeats during a held append pile up threads.** By reading: after the deadline reply the thread goes on waiting for the operations' lock, and each repeat starts another.
- **F-RP47B-10 · Three captures are tested on a stand-in only.** `save_note`, `save_checkpoint` and `add_rendering` run against a mock connection; only the turn is live.

## The two failures in the socket run

1. `OSError not raised`: F-RP47B-04, the product.
2. `None != 'offsite'` in `test_BK3_iii_…`: **the test is out of date.** Neither §14.2, §18 nor BK-3 (iii) names a field `copy`, and W-66 asks for exactly the fields of §14.2. The daemon used to add `copy: offsite, reason: unreachable` to every such refusal of a restored instance or restore operation, also when the local log had failed; the piece rightly took that out. The lost acknowledgement at position 2 is that of a decision, so by reading the reply must carry `pending: true` and the request ID. Test that there, and no `copy`. Position 4 comes from the completion of the restore, on another path, which can still name the copy; I did not see its reply. The owner's message loses the name of the copy. If it is wanted, D4 has to name the field.

## Answers

**a. F-RP47-01 to -07.** I ran the old probes again. -02, -03, -06 and -07 are repaired, -03 up to the window that the report names. -01 is repaired for the three cases shown, but see F-RP47B-01 and -03. -04: the transitive rule has its test and the idle term is gone. -05: **the builder is right.** §14.2 requires request ID, outcome and `result_available: false`; the two result fields "may" accompany them. The deletion's number would help, but it is no duty here.

**b. The proof.** Holds by reading: grants of another session, cancellations and schedules of another deletion, a repeated confirmation, the attestation for another deletion, archive entries, backup settings with the same switch. A single tag holds too. The fault is that each entry is judged alone. *Smaller rule to consider:* in one transaction apply the open earlier entries, without their results, compute the deletion's plan again, compare the digest and roll back. Same digest: it may pass. That covers all kinds and their combinations, and the tag proof could go. I did not build it; a correction may need the key service for this.

**c. The clock.** PostgreSQL's `clock_timestamp()`, which also sets `execute_at`; it is read in the serialized step just before the append and stands in the authenticated entry. A restore or a late reply does not move it, and an entry that does not authenticate proves nothing. If that clock is wrong, both times move together: a deletion can run early or late, but I found no way for one with an admitted cancellation to run. The controller settles the uncertain append first. A cancellation that restore left unresolved holds its deletion until the owner decides.

**d. The deadline.** Sent once per call, about two seconds after the barrier's commit, also with the decision append held, and only while a sender or worker is open. A repeat gets the true state: the same code while the fence is open, then the pending pair or the result. The restore's new request (`_deliver_reissue`) has no such watch.

**e. Counting.** It can fail; then only `release_unavailable` goes out. With the standby away it waits for the standby a second time first, by reading. It holds codes and sizes, no text. Form: F-RP47B-02.

**f. Result key.** Missing or replaced before the backup: no entry stays open, and start-up resolution passes. Not impossible: a key lost after admission leaves one, which other deletions pass but a start does not.

**g. Merge.** `_dispatch` keeps P35's reasons at the restore gate, now without `pending`, as asked. I saw no clash with P45R or P51 in `backup.py` and `purge.py`, by reading the places of the diff only.

**h. Still missing from Amendment 14.**

| Row | Missing |
| --- | --- |
| §14.2, RETRY-1 (b) | The `pending` reply while a resolver still works and nothing is refused |
| §14.2 deadline, BK-10 (g) | The watch on a held append for the restore's new request |
| §14.2 order | F-RP47B-01 and -03 |
| W-66 cases | Two and three services out together; `redact` and `set_session_grant` with a held fence; a repeat that overlaps a delayed append; Q4-1 (l) at the final part |
| W-66 order | Killed processes; after passing an entry, the listed archive and no `managed_complete` |
| W-66, BK-6 | Disabling the replica while a key outage remains |
| W-67 | Mirror and standby cuts live for the other three captures; both services out |

*What can go:* the tag proof, if the rule in b is built; `_undecided`, a second name for `_reply_errors`. I found nothing else of weight.

## What I examined

- **Realized results.** I ran `test_p47` (34 passed), the eight old probes (six ran through; the two on damaged keys printed their rows and then failed at the backup after the repair, as in the last review on F75) and five probes of my own on disposable stores. I read the replies, tombstones, open entries and warnings, and the two failure logs of the socket run.
- **Variants.** The tree and four copies with one change each. Three remove a safeguard that I saw no mutant for: two survived (F-RP47B-05), the controller's recheck of the schedule was caught. The fourth is the repair in F-RP47B-04. I did not rerun the reports' mutants.
- **Not examined.** Anything that needs Unix sockets, which the sandbox refuses: the replica tests, the assembled restore, a real standby. Also process kills, load, a real key service, the full suite, the raw logs that the reports name, and the changed worker test beyond its diff.
- **D1 and D2.** I relied on neither, so I searched for no recorded tensions there. No SERIOUS CHALLENGE.

## Hashes

`backup.py`, `daemon.py`, `deletion.py`, `purge.py`, `recovery_log.py`, `replica.py` and five test files (listed) differ from the reports' tables; the tree holds other merged pieces. The other seven changed test files match the tables and are not repeated here.

| File | SHA-256 |
| --- | --- |
| `scratch/P47B.diff` | `1361ffff8058ca97d58680ccf9b620de7c0ef893aa2c9431d7c40975f38202b1` |
| `workplans/active/UPMS_Increment_16c_Boost_P47B_Report_2026-12-26.md` | `6bdf23a16efa892ecfda2b90d1b360708a579938bcd1831cbe8d113be9f4b69a` |
| `workplans/active/UPMS_Increment_16c_Boost_P47C_Report_2026-12-26.md` | `a712e56acbcb92a944afd51c3943cea939e5d53e3f335777ab3aa5b58407230b` |
| `src/upms/backup.py` | `643417aab35a0e8f1f41dffc3e51b5366c35403539c215b06e5ef6466ac8a656` |
| `src/upms/committer.py` | `f0192a047ad81a4e927105241307c389fb313f2f0448fd3a7fbc7af3ec9d5461` |
| `src/upms/daemon.py` | `1fbb7447c5bf7eaf9f892b6d499d9c823921ff594974791b253f12d774ad0097` |
| `src/upms/deletion.py` | `c05b6c498bd67ecc35c29e7ad443c379de77f0d8d88a34b337683ec5af9c19f9` |
| `src/upms/delivery.py` | `e3f40624166fa21f6cce788978cd14c3ccf539747b30dc80c2d014fcbeedc856` |
| `src/upms/logged.py` | `3f6857deed03fc995eac8c2d98c42e557daa0005a2d3d20baabb03c2683677b6` |
| `src/upms/purge.py` | `332dccc428f83ea0bbaad87b32a78dc0f2d1c6c35058e92f54ffb823d8735253` |
| `src/upms/recovery_log.py` | `dc8892e044e11f815734b073f4cc20f97b263a6bfc5f5d3c2f9391da7f1fe667` |
| `src/upms/release.py` | `622187ea7b33c4ee1702fe66d073480e392a2ee374d33bd61d279ee7d9f4bf15` |
| `src/upms/replica.py` | `d307053115a33512ac0d22f89918d045a4da5ec7d2ccc51036d870b6336f543b` |
| `src/upms/restore.py` | `4658614231746d710aedd9984530f965c754500c6d2abfd0274e9b8ebc82a500` |
| `tests/review_mutants.py` | `55fcabf208df60643806b3fe4e07249bcdfcb884ec0e6cebb0ac4e14f2003c3d` |
| `tests/test_backup.py` | `9fee1e6fa8e7450a07ef07fbd237ae052f9fc99e089891ce77c5552623d221ea` |
| `tests/test_deletion.py` | `fdd0e9cc41c1fd219520d754a73e940a39004a814f21e5d8e08547d966a88169` |
| `tests/test_restore_assembly.py` | `e93ff4b9e22a10294f38279db9491af242ca12a6aa2a437336f53e9463af2b0e` |
| `tests/test_worker_leases_db.py` | `8c52e67c12a8c8c969c2e042a67654ff22f705c2d8808d91ec7a6542c884f1cf` |
