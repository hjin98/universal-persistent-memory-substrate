# UPMS increment 16c boost P51R · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (Sol) · Base F86, merged tree F89

# NO-PASS

Agents get their start page back, and the receipt is gone without loss. Three faults block: retention cannot run when the disk is full (01), and the new background check fails for good in two ordinary cases (02, 03).

## Findings by weight
**F-RP51R-01 · HIGH · With a full disk, old copies never leave.** `archive_ops.py`, `tick`.
- Retention now runs only if no backup is due. With the disk at its reserve the daily backup is refused before the build and stays due, so retention never gets a turn, on any target.
- Run: Dated 4 with four copies, the owner lowers it to 1, `disk_reserve` injected, a backup due. Three ticks: still 4 files. The same tick with no backup due: 1 file.
- Repair: after a refused or failed due run, call `_retry_retention` as well. Its own waiting time stays.

**F-RP51R-02 · HIGH · One damaged old copy hides all protection.** `backup.py`, `present_on_target`.
- The check wants every listed proved copy to be right, also the damaged old one that retention keeps. If one is wrong, the whole target reads `could_not_check` with no current copy.
- Run: Dated 2, one damaged old copy, two whole newer ones: "could not check", loss row `unknown`; after deleting the file by hand: `verified`, 2 copies. It lasts until the owner acts.
- `retention_failure` is then also wrong: `retention_verification_failed` instead of `ownership_unproven`.
- Repair: judge each copy by itself, and count those that verify.

**F-RP51R-03 · HIGH · The six seconds can starve the check for good, and it reads everything each minute.** `archive_ops.py` `check_protection`, `backup_worker.py` `_start`.
- One six-second window covers all targets and all files. When it ends, nothing already verified counts, and the next check starts again from the beginning.
- Run with a provider that answers each call in 0.8 s and offers digests: 1 copy 2.3 s, 3 copies 4.0 s, 7 copies cut off at 6.0 s. The whole local target listed after it then also read `could_not_check`. Each file costs one more full listing.
- Computed: a remote without digests at 10 MB/s passes only below about 60 MB in total. Four local archives of 1 GB mean 4 GB read every minute, near 6 TB a day.
- Repair: check the bytes in full once, at publication and then rarely. Each minute compare only one listing per target (name, size, digest or change time; for a local file also its inode and times) with that result. Give each target its own window and keep what was verified. Whether a listing with an earlier full check is enough evidence belongs in the owner's sentence (see f).

**F-RP51R-04 · MEDIUM · The status shows old history as the latest.** `backup.py`, `protection`.
- Last attempt, last success and the retention state come from the cached check, though they are rows in the database. Run: right after a good first backup the status said `last_attempt: None`, `last_verified_success: None`. After a second run it listed the removed file as current. After a failed run it still said `succeeded`.
- This lasts up to about 75 s, or a whole long backup. After two minutes only the protection is withdrawn, not this history.
- Repair: read the history fresh and cache only the presence of files; wake the check after each run.

**F-RP51R-05 · MEDIUM · A failing tick stops the check.** `daemon.py`, `_maintenance`. Both calls share one `try`. Run: four rounds with a failing tick, no check made; without the failure, a check. Repair: a `try` of its own.

**F-RP51R-06 · MEDIUM · The loss text carries a time where none is meant (the lead's three failing tests).** `backup.py`, `protection`.
- *The texts.* Core §12.7 gives the row "Everything"; BK-6 wants each statement to match its row. No text in force asks for a time inside it, and none forbids one. With no target, or only targets on this machine, the row follows from the settings, not from a check of files.
- *Where a time is true.* For rows that rest on a file found: `verified_off_machine` and `declared_only`. For "none" with a remote target, the time of the failed search is true but belongs beside the row. Before any configuration, or with no targets, no check is made and no time is true.
- *What the real service does.* Run: never configured, and all targets removed: text "everything", `archive_checked_at` empty. So the product is right there. The time in `test_none_before_any_configuration` comes from the test helper `observed_protection`, which invents a check. With one local target the product does say "everything (last checked …)".
- *Who changes.* The product: add the time to the text only for the two rows above. `archive_checked_at` and the L0 line keep it for all. The three assertions stay as they are. The helper should pass no observation if there are no targets, as the service does.

**F-RP51R-07 · LOW · "could not check (last checked T)" contradicts itself.** After a failed check T is the time of the try; after two minutes it is the last good check. Say "last tried" for the first.

## Answers
- **a.** 01: repaired. `get_overview` L0 and `get_context` take 0.12 to 0.14 s with all lines, with a remote target configured; they no longer contact any target. 02: retention repaired (3 files instead of 7, the file is named, deleting it by hand clears it); the status is not (F-RP51R-02). 03: the retry waits now, but the check reads more than before (F-RP51R-03). 04: no shared lock any more. 05 and 09: repaired (tests run and read). 06: repaired in a run. 07: the due backup goes first, at the price of F-RP51R-01. 08: no lock is held; the settings are compared again before each removal. 10: five checks instead of eight.
- **b.** Yes, it can starve: 02, 03, 05. A backup of more than two minutes lets the statement lapse to "could not check". A restart begins with "not checked yet", and the first round checks after its tick. Within two minutes a statement can be wrong, for example for a file just deleted. The time stands in `archive_checked_at` and in the L0 line.
- **c.** Yes by §§14.2 and 14.5: only a committed, authenticated disable releases the second log. An upgrade runs after a disable, so it is covered. Outage and restart: the log decides again (read). After a restore, results that did not survive stay unproved, as Amendment 19 asks (read, not run).
- **d.** Damaged files add only themselves. I found no early removal. The disk can still fill through 01.
- **e.** The merge is right: `payload_unavailable` arrives as the error's code and is handled as in F88. The new order itself is the fault in 01.
- **f. Not sufficient.** Proposed: "A protection statement may rest on a check at most two minutes old and shows the time of that check. Without such a check it says that protection could not be checked. Retention, upgrade and restore never rely on it." With it must change: Amendment 19's "for that statement"; the "three cases" of core §12.7 and T178 and "three warnings" in D4 §14.5, since "not checked yet" and "could not check" are new; core §12.7's table, for the row `unknown`; BK-6, which wants a warning "exactly in the warned cases" and an absent archive to stop counting (say: at the next check, at the latest after two minutes). This stays a **SERIOUS CHALLENGE** for the owner; the code runs ahead of the text.

## What I ran and did not check
Realized results produced: scripts `r1.py`, `r2.py` and the clock test of `x_pol2.py` in `scratch/rp51`, on synthetic archives, PostgreSQL over TCP, local targets and rclone's local backend, with injected delay, disk refusal and failing tick; 32 tests of the three P51 modules pass. A first run of `r1.py` mixed its targets: only its remote and maintenance parts are used, the rest was run again apart. Reviewed: diff, report, the lead's log of `test_backup` (3 of 138 fail). Not checked: a real provider, real sizes, power loss, a live second log, a restore, the upgrade tests, the mutants, the full suite.
Variants: one product version (F89); two provider speeds at three numbers of copies, to find where the window breaks. None was selected. No mutant was run. D1 and D2 were not relied on, so no tensions were searched.

SHA-256: diff `03ded2fce168c8be7f64983eabade2ee50ff807e07ffe052c5ae10f3acb595fd`; builder's report `495dad53008c39675e3e73c667a05514514a90c0d7a6650cf47c6fb8f07fa3c2`. Eleven of the 15 changed files match the hashes in that report. The merged ones differ: `archive_ops.py` `b96d3c89d13a13d68ffe6d5c9d40208f00110e0be584cb950e08a5d8faca9012`, `daemon.py` `92328160728dd6dbc96a832e02503a9bfe1f392c668388484811e1c16752be0e`, `review_mutants.py` `ebf70e880224649103849a5f3e4f732de69ab9090fdcd460a6bcb1bfd226a94b`, `test_archive_ops.py` `9cbab37b73c05198690dda45045a13b1c164394335e7ce8f4b3c621590ccb5c8`.
