# UPMS increment 16c · Boost P45 · Claude review

26 December 2026 · SSDP 7.2.1 · reviewer: Claude (Opus 5.6), a different model family from the author (Codex)

## NO-PASS

The main gap (F-A19-58) is closed for the places that the piece lists: a deletion no longer becomes `complete` while one of them holds service-made work. But the check brings new faults in ordinary use. While one deletion waits, backups and restores are refused at random. A crash at the wrong moment stops all later backups or restores. After a restore to a new folder, or after the loss of a local target, no later deletion ever becomes `complete`.

## Findings

**F-RP45-01 · high · Backups and restores are refused while a deletion waits.** `backup_work.producer`, `backup_work.exclusive`, `purge._retire`, `deletion.status_page`.
The purge runs every 0.25 s. As long as one deletion is `purged_live` or `managed_complete`, each run takes both work locks alone, sweeps and commits. With archives this can last for weeks, because D4 §12.6 waits for the owner's word. A producer that comes in that moment is refused at once and does not wait.
- Measured with one waiting deletion and the purge at the daemon's interval: 169 of 400 tries refused at machine load 23, 69 of 400 at load 7.
- `_restore_work` after a redaction: 21 of 40 refused, in a second run 10 of 40, always `archive_failed{target_unavailable, backup_work_purge}`.
- Reading the status also takes the exclusive locks. With one client polling `deletion_status` and no purge running, 51 and 58 of 100 tries were refused.

The scheduled archive tries again after 15 s. `upms backup run`, `upms restore` and the payload repair just fail, with a reason that points to the target.
*Repair:* the producer waits for the sweep, with a limit (answer c). Status shows the reason that the purge has already stored and takes no lock. The purge sweeps when something changed or about once a minute, not four times a second (12 to 15 `fsync` calls per second were counted while one deletion waited).

**F-RP45-02 · high · One long producer stops all other backup work.** `purge._prioritize`, `_retire`.
If a producer is active, the purge keeps the admission lock across its runs until that producer ends. A restore holds the work lock while it waits for the owner's "yes" and password (`_run_archive` runs inside `_restore_work`). An upload holds it for its whole length, up to 3,600 s without an answer. During that time the daily archive and the log shipping of the replica (`Repository.tick` is a producer) are refused. An owner who leaves a restore prompt open while a deletion waits gets no backups. D4 §14.5 promises the daily run.
Shown: with one producer held, three of three archive runs were refused; after its release the next one succeeded. The prompt and the replica part are read from the code. Before P45 there was no such link.
*Repair:* do not keep the admission lock between runs. Take the work lock in a restore only after the owner's answers.

**F-RP45-03 · high · A leftover without a valid mark stops every later backup.** `archive.py` (`mkdir`, then `mark_directory`), `backup._clear_staging`, `backup_work.remove_tree`.
The sweep removes a directory only if its mark names the same device and inode. No valid mark exists when
1. the process dies between `mkdir` and the mark;
2. the build was left by a program from before P45;
3. the device number changed at a reboot, which Linux allows (device-mapper volumes, disks found in another order). Power loss is a usual way to get a leftover.

Shown for a missing mark and for a mark with another device number: each `run()` ends with `archive_failed{incomplete, staging_not_cleared}` until someone deletes the directory by hand. The old code removed it by name inside the service's own private folder. By the same rule, unmarked `building-…`, `pending`, restore stages and test jobs stay and keep every deletion open.
*Repair:* in the private roots inside the data directory, a well-formed name, the right owner, mode 0700 and no link or mount are proof enough. For the names beside the data directory, bind the mark to the inode and the instance, not to the device number, and create the directory under a temporary name that is marked and then renamed.

**F-RP45-04 · high · After a killed restore no restore starts any more.** `restore_command._stop_work_cluster`, `_RULES`.
- A PostgreSQL that was killed or lost power leaves `postmaster.pid`. If its process is gone, `pidfd_open` fails and the code reports "not proven", though nothing runs. Shown with a dead process and with a real cluster that was killed.
- The list of allowed members lacks normal PostgreSQL files: `base/pgsql_tmp` with its files, temporary tables (`t3_16391`) and `pg_wal/00000002.history`. The last one arises in a promotion, so in every physical restore (`recovery_target_action = promote`). Shown on real clusters after a kill and after a promotion.

`_restore_work` sweeps first, so by the code the next `upms restore` is refused with `restore_staging_cleanup`. That hits the owner in an emergency. The changed test in `test_restore_assembly` demands that refusal for an unreadable `postmaster.pid`, and no test has a dead process.
*Repair:* no such process, or a process that is not this cluster, means: not running, go on. Drop the member list (answer f).

**F-RP45-05 · high · After a restore to a new folder no deletion ever becomes `complete`.** `backup_work.custody`: `roots`. (Question from the review of P46R, test BK4.)
*Is it true?* Yes, if the new installation uses another data directory than the lost one. The restored database still holds the old configuration revisions. `custody` takes every `data_dir` in them as a place to check, the old folder does not exist, and "not there" counts as "not proven". Nothing in the service removes the old revisions, so it stays for ever. A restore to the same path is not affected by this finding.
*Later deletions too?* Yes. On the merged tree I restored from an archive with the machine's folder gone, wrote two notes afterwards and deleted them one after the other. Both stayed `purged_live`, `backup_work_data_directory`, with `backup_work: unknown_custody`, although no archive, no backup and no unresolved copy was listed. Their keys stay `destroy_pending`. If the parent folder is gone too, the reason is `backup_work_busy`, which is false (shown with an added root). The `break` also skips the member check of every root sorted after the missing one.
*Smallest right rule:* **a former data directory that is confirmed absent holds nothing and is skipped; the current one must be readable.** The check gives up nothing real: an old disk that is only unmounted usually leaves an empty mount folder, which P45 already takes as clear. What the lost machine still holds is no place of this installation, and D4 §12.6 does not list it.
Tried in a copy, one line before the locks are taken: the same two deletions became `complete`, the keys `destroyed`, and BK4 passed **unchanged**. So the test is right and must stay. Two points for the real repair: only "no such file" may count as absent (`os.path.lexists`, which I used, also hides a missing permission), and the names beside the old folder (`.data.restore-…`) are still looked at if its parent exists.

**F-RP45-06 · high · A lost local target holds all deletions for ever.** `custody`: `targets`.
Every local target of every earlier configuration must be readable, for deletions of any age.
- Shown: a target is removed from the configuration and its folder is gone; then a new record is written and deleted. It stays `purged_live`, `backup_work_local_target`. The same run without the P45 check reaches `complete`.
- The author's own change of `test_BK5_failed_publication_attestation…` shows it too. The owner attests that the lost copy is destroyed, and the test must now create the folder again before the key goes. D4 §12.6 and BK-5 let the copy leave on attestation, and §15 records the key as `destroyed` when the last listed copy leaves. The test now accepts less than the texts promise.

*Repair:* an unreachable target holds only through its inventory row, which the owner can attest. Restore the old test. The rule of 05 is not enough here: an unplugged disk is a real copy, but its row already says so.

**F-RP45-07 · medium · A replaced instance often cannot be removed.** `cleanup_retired`, `_CLUSTER`.
After an archive-first restore the old instance is deleted against the same member list. `replica-backup/` (made by an instance with a replica) and `00000002.history` (an instance that came from a physical restore) are not in it. Shown for both: `restore_incomplete{cutover, restore_staging_cleanup}`, the old copy stays. The marker `.restore-retired` stays too, so by the code each later restore is refused, and the old copy with the deleted text remains on the disk.
*Repair:* as in 04. The marker already proves the directory.

**F-RP45-08 · medium · Not every partial upload is seen.** `custody`, local targets.
rclone writes to a local folder under its own name, `….upmsarc.partial.6e5ad425.partial` (rclone 1.76.0, killed during `copyto`). The name test of the sweep does not match it, so for a remote with a local backend this copy is neither cleared nor named. I did not follow one through to `complete`: the failed copy's inventory row normally holds the deletion until it exits.
*Repair:* accept the rclone suffix in the name test, or upload with `--inplace`.

**F-RP45-09 · medium · Paths below a symbolic link are refused.** `backup_work.directory`, used by `LocalTarget.head` and all locks.
Each part of the path is opened without following links. Shown for a target below a link: `names()` works, `head()` gives `target_unavailable`. For a data directory below a link, `producer` fails with a bare `NotADirectoryError`, which is no UPMS error. The replaced `head()` opened the path normally.
*Repair:* resolve the configured root once and forbid links only below it.

**F-RP45-10 · medium · The owner cannot see what to do.** Status gives one code, the first in the alphabet, without a place or a step. `backup_work_restore` can be a link, a stray file, a missing mark or a leftover job. `backup_work_busy` can be a missing folder. One harmless stray file in a private root blocks all deletions.
*Repair:* show the owner, at direct entry, the kind and the member name below the known root. Keep logs content-free.

**F-RP45-11 · low.** After an abort, `proc.wait(timeout=1)` in `backup_worker` can raise `TimeoutExpired`, which is no UPMS error and hides the first cause.

## Answers

**General.** (1) F-A19-58 is repaired for the listed places. The report names the open alias and Gate B cases, and says that a place that cannot be inspected holds a deletion; it does not say that this is the normal state after a restore (05). (2) Weakened: the daily archive, a restore after a crash, the exit by attestation, the destruction of retired keys. The changed BK-5 test accepts less than the texts (06). `test_deletion` got an extra purge run "to release the admission turn", which hides 02. (3) The new module passed here (19 tests, 68 s, load about 23). The mutant `p45_build_jumps_waiter` fails for the reason it names, but the test demands the fault of 02. No test covers a dead `postmaster.pid`, a promoted cluster, a missing mark, a lost target without a new folder, or a producer that meets a sweep. (4) No, see f.

**a. Places.** Covered: archive builds, physical builds and `pending`, log pieces, payload repair, restore work, stages, test jobs, the archive check of an upgrade (it runs in a test job), `.partial` files on local targets, upgrade images by name. Missed: rclone's own partial name (08). Not settled: leftovers in the spool and the secondary folder after the replica has been switched off, because `repository` is then absent and nothing looks there.

**b. Removing too much.** I found no way to a foreign file, by reading and with the module's link and stray-file tests. Links, mounts, hard links, foreign owners and replaced directories are refused, and only members seen in the walk are unlinked. The retained instance is left alone. After a crash in the middle the marked rest is taken by the next run. One point from reading only: a former data directory of the same tenant that is still in use as a second instance is swept too. Its running work is protected by its lock, but both instances then refuse each other as in 01. The danger of this piece is the opposite one: it removes too little and stops.

**c. The producer's lock.** Confirmed as a cause that fits X12: a redaction makes a deletion, the live service sweeps every 0.25 s, and the entry to a restore is refused with exactly this reason in a quarter to a half of the tries. That explains why X12 fails only sometimes. I could not run X12 itself: it needs Unix sockets, which this sandbox refuses.
- *Who waits:* the producer waits for the sweep, for at most about 10 s; a purge run took 78 to 218 ms (median) here. After that it is refused with a reason that names the deletion. The purge never waits. It leaves the deletion pending and comes back.
- *Both directions:* the purge takes the commit lock while it holds the work locks. So a producer must not wait for them while it holds the commit lock. I found none that does: the replica takes the work lock first. The archive's own lock is safe too, since the purge does not take it.
- *Pending for ever:* not through many short producers, because the admission lock keeps new ones out. But one that never ends (an open prompt, a hanging child) holds the deletion, and by 02 also all backups. Without the kept admission lock, scheduled producers come every 15 s at most, so a sweep finds a gap; a long upload delays `complete`, not `purged_live`.

**d. Locks.** Archive: archive lock (waits), admission and work lock (shared, no wait), advisory lock, then commits. Replica: admission, work, `.physical`, then commit lock, then spool lock (waits). Purge and status: admission, work (exclusive, no wait), spool lock (no wait), then commit lock. Restore: cutover, admission, work, `.restore`. Spool and commit lock are taken in opposite orders by replica and purge, but the work lock keeps the two apart. I found no order that stops both. That rests on this one lock and deserves a comment at `_primary_spool_custody`. While the network hangs, the archive or the restore holds the work lock, up to 3,600 s per answer. While the key service hangs, `destroy_scope_key` holds both locks exclusively during the removal of the key.

**e. Not provable.** See 05, 06 and 10. The deletion stays pending, the owner gets a code without a place, and one harmless file does block all deletions for good.

**f. What can go** (about 150 of 550 lines, an estimate):
- the member list `_RULES` with its parts and the `rule` argument of `_tree`. A marked or private directory is the service's own. The walk by descriptor, the mount check and the link check stay. This also repairs half of 04 and all of 07. The test that keeps a foreign file inside a marked build goes with it; I found no text that asks for it;
- the lock and the generation check in `status_page` (01);
- `_prioritize`, `close` and the `priority` argument, and with them `continuing` and the `.restore` lock, which exist to get around the kept admission lock (02);
- the hold on unreachable former targets, where the inventory row already holds the deletion (06).

The two raw system calls are needed here: this Python has neither `os.pidfd_open` nor `signal.pidfd_send_signal`.

## On the texts

No SERIOUS CHALLENGE of my own. D4 §12.6 states when a deletion becomes `complete`; this piece adds a condition without an exit for the owner. If the D4 owner wants it, it needs a text with that exit. Until then the exit by attestation must work as written. I relied on no D1 or D2 authority.

## Not checked

X12 and all tests that need Unix sockets; the replica path in a running system (02, a); a real power loss or a real change of device numbers; the Gate B adapters; the 24-hour run; 21 of the 22 registered mutants (one completed, a second was cut off by a restart of the host application).
Realized results: my own runs on disposable PostgreSQL clusters with synthetic text, the new module, BK4, one mutant, and the author's log lines for X12. Variants of the product: the merged tree, one control with the custody check switched off, one registered mutant, one copy with the rule of 05; each chosen to separate a cause, none selected by result.

## SHA-256

Files of the merged tree as I read and ran them. Those that other pieces also changed differ from the table in the P45 report.

| File | SHA-256 |
| --- | --- |
| `scratch/P45.diff` | `c196ca8813be94be1a0381b54efd573800ce8ded0ecba6bc712d2773004bef94` |
| `workplans/active/UPMS_Increment_16c_Boost_P45_Report_2026-12-26.md` | `0fd58289dff46cc0f730cb4c94bd4feef68a204f53a65ce1df91433994a73ea5` |
| `src/upms/archive.py` | `1ffdf817e6bd7059214762cc5117172fcbefce2567ea9fac5d60aa794a382099` |
| `src/upms/archive_ops.py` | `abef5a805988c851c88589f79e444369ea9fb0b91376c7847179f97be4a523e7` |
| `src/upms/backup.py` | `618f8e644b58c9f3b82deb4c0d5f7f342d3fcee327fd857cab024d4cc3d0cc1e` |
| `src/upms/backup_work.py` | `e0ac8b62334a136a80776c630112e2857882bad4aa03e79e7ba528d7e557bb14` |
| `src/upms/backup_worker.py` | `241a2d869c35c69f1ed905ddc7dd99fbbd9f66bb610cf0f37eaf40057e8c8c13` |
| `src/upms/daemon.py` | `c7ea1aa6ff09ad9557b7e2e6946aa69bb8fa311a3b18601d0dc94c352105a865` |
| `src/upms/deletion.py` | `b4180cf378114d57f07b1ed2a74ac19b32bf25fba982e48ab7ee9c6eb2de5fc9` |
| `src/upms/keys.py` | `43394f89f1b3b084951ba2b62eee0e314a8199ffa4ebc8b7931ecc52097e9780` |
| `src/upms/purge.py` | `eb53f1e3aa4c429b7ea5daba5fe8bf503296769362569e44a5127d299d6ec7e7` |
| `src/upms/reconcile.py` | `5189b96c2b9a7484446860ba61fc887c22ba8fa285d0fd375b9bd458ef975150` |
| `src/upms/replica_backup.py` | `84074dfeb6e0940cf363471156645eb86e5bc1a25078f4aa439276a42d88b1ef` |
| `src/upms/restore.py` | `fe7a7b29459c141b4aaf64ea2d3abeeb7184506e6d4cd2d1e2e8ac4493bc7f66` |
| `src/upms/restore_command.py` | `8b73647c89b602092b617fba6edb387e13af31660f3bfb2dccd806a66ebed0c2` |
| `tests/review_mutants.py` | `97bbf8d9995e7583854a606274c3fa908876d8b963419f68c7b50cfe162864a7` |
| `tests/test_archive_ops.py` | `3585c3529c8fe5f5fbfbbfca2d2b152fe2b6f165413fd92627714e056cc25dbe` |
| `tests/test_backup.py` | `027b5c843485a6364ff93853b6f14d303e4d93a34be9481c36752c8f0ac93beb` |
| `tests/test_backup_work.py` | `a70fc40623494cc44c030075541aef3ff54c2df38346653a061caadc1f2a6add` |
| `tests/test_deletion.py` | `74ae5dbcb101350831e99936577175736ac403ffe60a5f508814d63e6eba5a96` |
| `tests/test_keys.py` | `0fd66cef618c5f0cd386c4e975bace3a2161ea0a039b8b399fe0559708ac957c` |
| `tests/test_replica.py` | `34d8fa9a9abf2d4785e2113747727061443d26863a955cf7ce6ceb59c3f68fc4` |
| `tests/test_restore_assembly.py` | `64ade1b3257b943d3c98e360aa81083f39c57a2dd2632b10ca57bab3a1cc4e1a` |
