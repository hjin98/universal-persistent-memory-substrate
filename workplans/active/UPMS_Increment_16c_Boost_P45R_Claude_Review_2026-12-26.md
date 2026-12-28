# UPMS increment 16c · Boost P45R · Claude review

26 December 2026 · SSDP 7.2.1 · reviewer: Claude (Opus 5.6), a different model family from the author (Codex)

## NO-PASS

Most of the P45 review is repaired, and the ordinary use works again: no backup or restore was refused while a deletion waited. One new fault can delete the only copy of the old instance after a physical restore (01). It has a one-line repair. Four medium findings leave deletions waiting for hours or for ever, or stop backups, in particular set-ups.

## Findings

**F-RP45R-01 · high · A physical restore can delete the old instance that it must keep.** `restore_command._discard_stage`.
A physical restore over an existing instance exchanges the two directories and keeps the old one (`.restore-retired` = `retain`), because no archive of it was made. `_discard_stage` then compares two paths: the staging path, which now has its symbolic links resolved (`_published_name`), and the retired path, which has not (`_retired(Path(cfg.data_dir))`). If a folder above the data directory is a link, they differ, and the old instance is treated as an unfinished stage.
- If the old instance itself came from an earlier restore, it carries the stage's mark. It is **deleted**, and the restore reports success.
- If not, it stays, but the finished restore ends with `restore_incomplete{cutover, restore_staging_cleanup}`.

Shown with the product's own two last steps (`_publish`, `_discard_stage`) on small directories, four cases: without a link both are right, with a link both are wrong. I did not run a whole physical restore. Until P45R such a path was refused at the start (F-RP45-09), so this piece opens the way. The new tests cannot see it: the fixtures `ShortSocket` and `FilesystemRecovery.configuration` resolve the data directory first.
*Repair:* `_retired(backup_work.data_root(cfg.data_dir))` in `_discard_stage`. In a copy with this line all four cases were right. Better still, resolve the path once when the configuration is read; then most of the 21 calls of `data_root` and `under_data` can go and this kind of mistake cannot return. Add a test with a linked parent and a marked old instance.

**F-RP45R-02 · medium · The minute limits the pages, not only the sweeps.** `purge._retire`, `CUSTODY_BATCH` = 16, `RETIRE_BATCH` = 64.
Each sweep settles one page: 16 deletions and 64 keys. Before, that was four pages a second; now it is one a minute.
- Shown: 40 deletions that nothing holds. The first was `complete` after 4 sweeps, the last after 6.
- By the code: with 1,000 deletions waiting for an archive, each one is looked at about once an hour, and needs two looks after its last copy has gone. 10,000 retired keys take about 2.6 hours for one round. Keys that an archive still holds fill the pages too.
- The report says that the shown observation is at most one sweep old. That is true only up to 15 waiting deletions.

The live text is not affected: a purge removes the wrapped unit keys itself. The tests call `tick()` without the pause and so do not see it.
*Repair:* keep one sweep per minute, but go through all pages while its lock is held, with a bound on the time.

**F-RP45R-03 · medium · An absent former folder still holds every deletion if its parent cannot be written.** `backup_work.custody` → `exclusive(root)`. Rest of F-RP45-05.
To check a former data directory the sweep creates a lock file beside it. On a new machine the parent may exist and belong to someone else, for example `/srv`. Shown with a parent of mode 0555: a later deletion stays `purged_live`, `backup_work_busy … PermissionError`, and the owner has no step to end it. Where the parent is writable, a lock file is left in a folder that is no longer ours.
*Repair:* if the former directory is absent and its readable parent holds no `.<name>.restore-…` and no upgrade image, skip it before taking a lock.

**F-RP45R-04 · medium · A removed rclone target of type `local` holds every later deletion for ever.** `custody`, `local_binding_unproved`. Rest of F-RP45-06.
Shown: such a target was configured, never used and replaced; a record written afterwards and deleted stays `purged_live`, `backup_work_alias`, with an empty list of backups. The report names the case as open, but not that it holds all later deletions and has no exit. D4 §12.6 lets a copy leave through its inventory row.
*Repair:* the same rule as for local targets: a target that is no longer configured holds only through its rows.

**F-RP45R-05 · medium · A data directory that is itself a link stops all backups.** `data_root`. Rest of F-RP45-09.
Only the parent is resolved. Shown on one instance: the archive run works; the same run after the folder was moved and linked ends with `archive_failed{incomplete, staging_not_cleared}`, and deletions stay `purged_live`, `backup_work_data_directory … NotADirectoryError`.
*Repair:* resolve it, or refuse it clearly at start. A restore already refuses it.

**F-RP45R-06 · low · Two tests describe the old behavior, and the report does not say so.** `tests/test_restore_assembly.py`.
*`test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept`* (the coordinator's socket run; it failed on F75 too). **The test is wrong, not the product.** The purge now sweeps the folder of a dead test restore itself. In my probe the folder was already gone when the completion ran, and only then came `managed_complete`. With a live writer the folder stayed and the deletion stayed `purged_live`, `backup_work_busy`. So nothing is claimed while the copy exists, which is what D4 §12.6 asks. D4 §14.7 lets the next test restore remove such a folder; an earlier removal does not break that. I judged this from the log, the code and my probe, not by running this test.
*Repair:* let the test check that the folder is gone at `managed_complete`, and add the case where the job's lock is still held. Do not go back to a sweep only at start.
*`test_BK5_BK1_crashed_staging…`* passes `restore_staging=` to `_status` by hand. No product code does that any more, so this part proves nothing.

**F-RP45R-07 · low · The owner does not learn what is running.** An open restore prompt, a long upload and a failed check all show `backup_work_busy <data folder> <error name>`. *Repair:* for a held lock say "a backup or restore is running".

## Answers

**a. The eleven findings.**

| P45 | State | How I know |
| --- | --- | --- |
| 01 | repaired | 0 of 400 producers and 0 of 20 restore entries refused at the daemon's pace; 0 of 200 with a sweep every 0.05 s (load about 19) |
| 02 | repaired | three archive runs of three passed while another producer was held |
| 03 | repaired | missing mark and other device number: removed, backup `current`. A filled sibling without a mark still holds deletions, as the report says |
| 04 | repaired | dead process, killed cluster, promoted cluster; a promoted orphan that was still running was stopped first |
| 05 | in part | BK4 passes unchanged; see 03 |
| 06 | in part | local targets repaired, the old BK-5 test is back and passes; see 04 |
| 07 | repaired | `replica-backup/` and `00000002.history`: old copy removed |
| 08 | repaired | read, and the module's test with a made-up name; no real rclone run |
| 09 | in part | links above the folder work; see 01 and 05 |
| 10 | repaired | place and kind are shown to the owner at direct entry only; see 07 |
| 11 | repaired | read, and the module's test |

**b. The wait of ten seconds.** I found no producer that waits while it holds the commit lock or a lock that the sweep takes. The archive run waits with its own archive lock, which the sweep does not take. The replica waits before `.physical`, spool and commit lock. No request of an agent starts a producer; `backup_run` is for the owner's command line only, and that command can wait up to ten seconds.

**c. The open prompt.** It is shown, but not named (07). It does not stop a daily backup or the guard archive (run, and the module's test). Deletions wait as long as the prompt is open.

**d. Between the last exit and `complete`.** The owner sees `purged_live`, then `managed_complete`, then `complete`, one step per sweep that reaches the deletion: up to two minutes, longer by 02. The status can show an old reason: after I removed the blocking file it was still named until the next sweep. The error is on the safe side, `copies_may_exist` stays true. The answer does not say when it was observed. The other way round, `complete` is written only under the lock after a clear sweep.

**e. Removal by name, owner and mode.** I found no way to a running job's work: every producer holds the shared lock, its children inherit it, and the sweep needs it alone. In the private roots a file of the owner's goes only if they put it into a folder that has the service's own name form. Links, hard links, mounts and other owners are refused. The one loss I found is 01, and it comes from a wrong path, not from this rule.

**f. What can still go** (about 40 to 50 lines, an estimate):
- the parameter `restore_staging` of `deletion._status` and its three uses (no caller in the product);
- `claimed` for archive claims: they lie in the private staging root, so `private` is enough; then only the replaced instance needs its own proof;
- the marks `physical` on files in the spool and the work folder: these places are private and are cleaned without a mark. The secondary folder still needs it;
- the calls of `data_root` and `under_data` spread over five files, if the path is resolved once (01).

**g. The merge with P47.** The two do not disturb each other. A deferred result holds no deletion back, and need not: it contains only the deletion's identity and the word `requested`. The purge seals it after the sweep, in its own commit. The work areas hold `complete` back as before, and `_completion` replaces only its own entry in `surfaces`. One weak point from reading: an error in the sweep's commit skips the sealing in that run; the next run comes a second later.

**General.** (1) See a. The report names the alias case and the unmarked sibling as open; it does not name 01, 02, 03, 05 and 06. (2) New against F76: 01, 02. (3) Four registered mutants failed for the reason they name. The module passes: 37 tests, one skipped for sockets. The cadence test does not depend on the date or on load. (4) See f.

## On the texts

No SERIOUS CHALLENGE. I relied on no D1 or D2 authority.

## Not checked

Everything that needs Unix sockets, which this sandbox refuses: a whole archive or physical restore, X12, the replica in a running system. The coordinator's log covers `test_restore_assembly`, and I read only that log. Also: real rclone, power loss, a real change of device numbers, Gate B adapters, 37 of the 41 mutants, the 24-hour run.

Realized results that I produced: the probes in `scratch/r_fs.py`, `scratch/r_db.py` and `scratch/r_demo.py` on disposable clusters with synthetic text; the module `test_backup_work`; BK4, two BK-5 tests, the scope-key test and `test_p47` (all passed; `test_p47` has three expected failures). Besides the merged tree I ran five variants of the product, none selected by result: one copy with the repair of 01, to test that repair, and four registered mutants, chosen for the holds that matter most. A first run of the four mutants stopped at the disk reserve and was repeated.

## SHA-256

The merged tree as I read and ran it. Eight of the 14 changed files have the hashes in the author's table. These six differ, because other pieces changed them too.

| File | SHA-256 |
| --- | --- |
| `scratch/P45R.diff` | `698e56347559132d3b454fdedb1c9632601aee38cea20012ead1b4a5b55c88bd` |
| `workplans/active/UPMS_Increment_16c_Boost_P45R_Report_2026-12-26.md` | `020d4e8c04bc36b4c682939a825c199f5c4c687c28c431aecbf0be026187d858` |
| `scratch/f79a_restore_assembly.log` | `c233328da6f2823893fb4ecfb7c0b70cce88f8ab34497ec4339be46654054011` |
| `scratch/r_fs.py` | `eb87c5dc988eebcb8c231a9f6c2ae6902a6c108a0cf406d4952d751c7c09356f` |
| `scratch/r_db.py` | `d1158c62698dc9e5b84c8f8431067a6b9c838dd6704775947bea0622afc81368` |
| `scratch/r_demo.py` | `0355015b46bb7deb82daae28cc1f917bd84946de5b512f0133ad167bd552f0b0` |
| `src/upms/backup.py` | `a78841f1d675e9f303da8ef822418c4e7249d591cd8f3958881e5def36c57053` |
| `src/upms/daemon.py` | `dee7f83b706b593c7baac6ae3f251eddb62049c55b732f40902355ce31256821` |
| `src/upms/deletion.py` | `90a92ab51a90e7d8437677cd6d8e56fceaad998cbb6642c9dd8d409316355d69` |
| `src/upms/purge.py` | `6ce2eee83aa0f931abe95aae64e324318d96424101830e4e12669a7cfd6c4070` |
| `tests/review_mutants.py` | `55ea9dd2a5fafe56a783ced6b4763c2cf75a90b130bd79738bcd732ceec0a288` |
| `tests/test_deletion.py` | `5e46bc699afa0d51404ecd696b2efa68b8fdc25d56564f228a88ebe23b61c2ad` |
