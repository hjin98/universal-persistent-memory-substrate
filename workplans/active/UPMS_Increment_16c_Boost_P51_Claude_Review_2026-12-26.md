# UPMS increment 16c boost P51 · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (Sol) · Base F79, merged tree F81

# NO-PASS

The proof rule itself is sound: one function decides what is published, and no older copy went before the newer ones were checked. Two faults hit ordinary use, though. The new check runs inside every start of an agent's context, which then comes back empty (F-RP51-01). One damaged old file stops all later removals (F-RP51-02).

## Findings by weight
**F-RP51-01 · HIGH · Agents get an empty start page.** `daemon.py` `Instance.protection`, `overview.py` `backup_warning`, `backup.py` `protection` and `present_on_target`.
- `get_overview` L0 and `get_context` build the backup line inside the 200 ms budget of D4 §11.1. That line now reads every eligible copy on every target in full. For a remote target it also starts a transfer process.
- Measured through an agent's session, with six hub entries:

| Case | Time | Hub lines returned |
| --- | --- | --- |
| Local target, tiny archive | 0.14 s | 4 on the first page (`partial: false`) |
| Local target, the check takes 0.1 s | 0.23 s | 0 (`partial`, `stale`) |
| Local target, the check takes 0.3 s | 0.68 to 0.71 s, checked twice | 0 |
| Remote target (rclone, local backend), tiny archive, no added delay | 1.25 to 1.31 s | 0, in 3 of 3 calls |

- F79 made no file check in the same calls (0.04 to 0.06 s, with and without the added delay).
- This machine hashes about 1.4 GB/s, so roughly 150 MB of local archives in total uses up the budget (computed, not run). A remote without a digest is downloaded in full; one transfer may take up to 3600 s.
- The proof lookup grows as well: 10, 18 and 31 ms after 5, 25 and 60 publications. It opens the sealed result of every past publication, removed ones too.
- Shortest repair: let the maintenance loop make the check and keep its result with its time in memory. L0 only reads that. `upms backup status` may check afresh, within a stated bound.
- **SERIOUS CHALLENGE (D4 §14.5 as amended, against §§11.1 and 14.5 "within the L0 budget").** Amendment 19 wants evidence "for that statement"; L0 has 200 ms. For a remote target both cannot hold, unless L0 warns wrongly each time. Proposed for the owner: a statement may rest on a check of stated age, and shows that age.

**F-RP51-02 · HIGH · One damaged old copy stops retention, and the disk fills.** `backup.py` `_retain`.
- The removal now first reads the old file's header. If that is not this archive's, it raises and ends the whole pass. The oldest copy comes first, so every later run stops at the same file.
- Run with Dated 3 and one flipped header byte in the oldest copy: 4, 5, 6, 7 files after four more backups. F79 stayed at 3.
- The status gives the reason `ownership_unproven` but not the file name. Deleting that file by hand should clear it, since a name no longer listed gets its exit recorded (read, not run).
- Keeping the file is right. Stopping is not. Repair: record the reason, go on with the next candidate, report at the end, and name the file.

**F-RP51-03 · MEDIUM · A blocked removal rereads the kept archives every 15 seconds.** `archive_ops.py` `tick`, `retry_retention`.
- `retention_pending` has no waiting time; the old rule had one minute. In the state of F-RP51-02, four ticks made 12 whole-file checks with no backup due. For a remote without a digest that is a full download each time.
- Repair: a growing wait after a failed retry (for example 1 minute up to 1 hour), and none after a change of the inventory.

**F-RP51-04 · MEDIUM · The status can say "not protected" although the copy is whole.** `archive_ops.py` `protection_reader`, `backup.py` `present_on_target`.
- The remote check borrows the lock of the test restore, without waiting. If a test restore or another status or L0 call holds it, the refusal is swallowed and counts as "copy absent". Run: `effective` true, then false while the lock was held.
- The other way round, a test restore is refused with `test_restore_running` while a status call reads (read, same lock).
- Repair: follows from F-RP51-01 (one checker). Show "could not check" apart from "absent".

**F-RP51-05 · MEDIUM · The receipt is not needed, and without it a proved success is lost.** `publications`, `publication_receipt`, `_receipt_mac`, `_save_replica_receipt`, `_remember_replica_receipt`.
- D4 §14.5: after a disable, waiting operations "complete with local durability". §14.2: resolved means durable in every *enabled* copy. So once a later disable is committed, the local decision is enough. The code still asks for the second log or a receipt. Run on the builder's small log fixture: a publication made in mode `replica`, then a later disable, no receipt: not proved.
- An upgrade refuses while the replica is enabled (`online_replica`), so it always runs in this state. An owner without the receipt gets `no_verified_archive`. This is F-P51-01 of the builder's report: reachable by a crash between acknowledgement and receipt, a failed receipt write (suppressed), or a disable during an outage of the second log.
- Repair: ask for the second log only if no committed disable follows the decision. The receipt, its key code, its file handling and its tests can then go.

**F-RP51-06 · MEDIUM, older than P51 · "Newest" goes by the wall clock.** `_kept_publications`, `_rotation_order`.
- Run: one backup made with the clock two days ahead, then three normal ones on a Single target. Each new backup reported `current`, no failure, and removed itself; only the old file stayed. F79 does the same.
- Amendment 19 now asks for the *newest* publications. Repair: order by the cut, which the upgrade already uses.

**F-RP51-07 · MEDIUM · A failed retry hides a failed backup.** `archive_ops.py` `tick`.
- The retry runs before the due backups. If its transfer process fails, the tick ends there. Run with a set trigger list and an injected transfer failure: the due local target got no attempt and no failure record in two ticks. Without the pending retry, each tick recorded a failure. So `last_attempt_failed` stays silent.
- Repair: run the due backups first, and catch the retry's error by itself.

**F-RP51-08 · LOW · Settings wait for the retention check.** `_apply_policy` holds the configuration lock during all reads (seen in a run). An owner's `backup config`, the switch-off of the replica included, waits as long as the target takes. Repair: compare the revision again before each removal, without the lock.

**F-RP51-09 · LOW · Whole copies from before P51 count as absent.** They carry no size and digest, so `_verify_present` is false. After the change the status warns until the next backup, and Dated N cannot remove for up to N backups (read). `signed_identity` already identifies such a file for the rescan; use it here.

**F-RP51-10 · LOW · More reads than needed.** One Dated 3 run makes 8 whole-file checks: 3 for the manifest's protection view while the build holds its snapshot, 2 for the new copy, 3 for retention. With F-RP51-01 repaired the first 3 go.

## Answers
1. **Repaired at the cause?** Yes for missing sealed results, an absent file in the status, and removal after the successor vanished. The report names the read cost only as a "timing tension"; it did not measure it.
2. **Weakened?** L0 and context (01), retention (02), status truth (04). Changed tests: most moved from the plain function to the writer's. The older "keeps its place" test now expects no protection under a changed remote name, as the text asks. No test guards the time or the number of reads.
3. **New tests.** The 21 in the two new modules pass here. They would fail on their faults for the right reason, as read. I saw no date or load dependence.
4. **Smallest?** No: the receipt (05) and the second reader (04) can go.

- **a.** One place: `publications`. Retention, upgrade, status and the deletion trigger ask it. Restore discovery and the deletion's list rightly do not. Missing seal, recorded exit and attested destruction are handled (tests read and run). A deferred seal counts as unproved (read).
- **b.** I found no early removal. All required names are checked before each removal, per target. A crash after the removal is finished by the next run (read). The gap between check and removal is one call and cannot be closed.
- **c.** Yes, see 02, 03 and 06.
- **d.** Yes, both wait: up to 3600 s per transfer. No old observation is shown as current.
- **e.** Not needed, see 05.
- **f.** It refuses before the mark and any step. The words say that the newest archive is missing, damaged or incomplete. They could add its name and "make a new backup with the present code".
- **g.** Reachable, see 05.
- **h.** Yes. Run and retry take the same writer lock, work lock and database lock, and exits go through the same recorded transition.

## What I ran and did not check
Realized results produced: four throwaway scripts on synthetic archives, PostgreSQL over TCP, local targets, one rclone remote with a local backend, and F79 as a control for 01, 02, 03 and 06. Delays were injected where the table says so. Reviewed: the builder's report and tests. Its logs were not opened.

Variants: two product versions (F79, P51), compared on the same scripts to tell new faults from old ones; within them, three added delays per L0 call, to find where the budget breaks. No variant was selected and no mutant was run. The first two tries of the clock test and of a test of the build's pin were wrongly set up and are not used; the pin's third try showed no failure, and I draw nothing from it.

Not checked: a real provider, real archive sizes, power loss, a second log on another host, the upgrade tests (read only), the full suite, the 24 mutants, `tests/review_mutants.py` beyond part of its diff.

D1 and D2 were not relied on for any judgment here, so no tensions were searched there. The core manual was not in the tree.

## SHA-256
| File | SHA-256 |
| --- | --- |
| `scratch/P51.diff` | `634c3e9b422e4fda598e27c9bc9c2c29d96af7a6eb0bf023bc2cf110b2022e0e` |
| `scratch/UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `workplans/active/UPMS_Increment_16c_Boost_P51_Report_2026-12-26.md` | `f4c7721a69990c6402083ca8cdeeb58bb35cfe28283a091f74bb5c21e426bc19` |
| `src/upms/README.md` | `1d9d8565af0adfa7cbdabc03162eaa8b48f94a6eb95e385e0bc9794cc5bdee74` |
| `src/upms/archive_ops.py` | `947eaa7762d14e544b7318374c63b0ef5b0c49c17dcc6f5bb8b9147fb5ed6b5d` |
| `src/upms/backup.py` | `9735a1998dfeb6d52d2dab53e007beaa98a08f4022b28ec315406231eb05ecb3` |
| `src/upms/backup_worker.py` | `5ebe21305c3fa04dbedfc57f544225a4fcb9ba03ae85bd816eeb9b8220fcbfc3` |
| `src/upms/daemon.py` | `a1b6fd20263fa6355aac7639db04f19b23722a553db3d47fd73ffe6355e47453` |
| `src/upms/recovery_log.py` | `180177cd166fed873d1a664e76920d1386c59752123177eb12d9dbb1151d76c2` |
| `src/upms/upgrade.py` | `d2b4ebd63eadf815d93958410ed95301482f2163f0d0416bdf0c5e0cf8ca9782` |
| `src/upms/upgrade_fallback.py` | `22773f7a4f487d77e23d00f2ceaf14c074d6c9b5af25ce269fa42f200ad5f169` |
| `src/upms/upgrade_in_place.py` | `8fefb7a5d98ebe6513be6aa8e34fb940d49dfcc82b96998e197c4e317714275c` |
| `tests/review_mutants.py` | `5eb28f5a413128d8e67cae8909156f7a11ca20a95930e2a91c575f4e4d9dd4e1` |
| `tests/test_archive_ops.py` | `c67d5aa4199fd6af83c850c9b82ecd7e98af94e02cfd37a305bcf72aebb960f4` |
| `tests/test_backup.py` | `8ab15e086a2dff0fa9c3ae7bfdcf38df2e01d9cd534e9010a2f18b965b74e4c6` |
| `tests/test_backup_p51.py` | `d4f176708dc9040b99c76efe5296dc843c28cf5ae6affb98e3acca0e309a476b` |
| `tests/test_backup_p51_policy.py` | `8141b80e6fb715f4b96b6ed47801828cc9f84333452c46c04b711409d9e8b9d2` |
| `tests/test_deletion.py` | `3784b0c3e421c2fb4f047af3a24b0ff53f54164c23a62859db6f096671956065` |
| `tests/test_increment16c5_db.py` | `1a27d977b5d3b89b2e3622d43fa9c14e2ef209ec5449ad0fcacbebd931273cab` |
| `tests/test_increment16c8e_db.py` | `2a55f3c56fd64043b625b3e6ed254a94cf7bab3c7a7a7c2a70f28c1a5a23e75a` |
| `tests/test_upgrade_one_transaction.py` | `b6e606a157b275bd76f2ec7e565d4852fe1f59fb5cc3741276cbc5ea8e82348a` |

In the merged tree, `README.md`, `daemon.py` and `review_mutants.py` differ from the hashes in the builder's report; the other 15 agree.
