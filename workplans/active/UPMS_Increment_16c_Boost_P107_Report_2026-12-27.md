# UPMS P107 · Repairs of review B81

27 December 2026 · SSDP 7.2.1 · D4 0.86 and evidence 1.90 with Amendments 1 to 4, 6 and 7 · D1 1.22 · D2 1.18

All nine findings are repaired as ordered. None was wrong. `src`: **99 lines added, 42 removed** in eight files. No schema, contract or ratified text changed.

## What changed

| Finding | Change and reason |
| --- | --- |
| F-B81-01 | `deletion_status` works its scopes out on each assembly. If a page names a record in a scope that its release right lacks, it is assembled again. Before, a first tag in another scope gave `release_unavailable`. |
| F-B81-02 | A row that only a later tag withholds is named only if the owner may still write in the deletion's scope, as for the rows shown at the preview. This holds for `deletion_status` and `status`. The page's release right holds the row's scope, so a right withdrawn before sending stops the page. |
| F-B81-03 | The status names at most 32 restricted records for one deletion, 5,000 in all, and 10,000 deletions. A cut list has `restricted_total` and `next_call` (`deletion_status`), or `scheduled_deletions_total`. `restricted_counts` counts the named rows only (D-249, point 11). |
| F-B81-04 | A survivor with two roles stands once: `effect` as before, and `effects` with both. Preview, receipt, status and list agree. |
| F-B81-05 | A new text is checked for UTF-8, form, size and secrets before its author is compared and before the old text opens. The edits of a rendering are screened before its source opens. |
| F-B81-06 | T145 has a reference of its own for borders: runs, signs, generations, gaps and kinds of atom. F-ENV plans now include phrases that fit a published sign. The program was right; no `src` change. |
| F-B81-07 | Lost payload or log in the archive: `archive_failed` with the part and `cause=unreadable`. Damaged: the same with `cause=digest_mismatch`; a damaged log answered `recovery_log_unavailable` before. New disk: `restore_incomplete step=load reason=archive_load cause=io_error`. Ordinary and test restore agree, also when the test restore reads the archive again. The command prints the cause. |
| F-B81-08 | The log check leaves out only what `_show_recovery_kit` writes. The exemption by the shape of the line is gone. |
| F-B81-09 | A rebuild that really fails twice to open a text keeps "2 failures", its reason and its mark through a lost connection, a planned stop and an ended worker. RF1(d) asserts `cancelled` and follows the token of the body. |

**The cut (F-B81-03).** No text in force forbids it. D-247 says that each step of the deletion, "status" included, "names every record that only tags withhold", and applies "this entitlement to tenant status, including scheduled-deletion listings". I read the first as the deletion's own status, which still pages through all, and the second as a right to see and no duty to list all. One frame of 8 MiB forces some cut. Amendment 8 could say so.

**Kept of Codex's edits:** `_survivors`, `_effect_fields`, the write check of late rows and the number 32 in `deletion.py`; `_show_recovery_kit` with its use in the log check. **Discarded:** its changes to `release.py` and the restructured rights check. `restore.py`, `errors.py`, `lifecycle.py` and `daemon.py` were written again in smaller form.

**A side effect.** A deletion scheduled by an older build, with a survivor of two roles, ends as `preview_changed` and the owner is asked again. That is the safe direction.

## SERIOUS CHALLENGE, still open: T145 (F-B79-01, for Amendment 8)

T145 fails "any skipped exact-route input" and "every incomplete exact comparison". D-248 has a border that may hold the words reported as undecided, so a right program fails that sentence. D2 §9.4 asks only for agreement. Proposed sentence for both places:

> "A span that D4 §10.2 leaves undecided at a border is no failure if the independent reference, from the runs, signs, generations, gaps and kinds of atom of the fixture, leaves exactly the same spans undecided for that plan, and the answer says so. Any other skipped exact-route input, any cut to exact execution or group assembly, and any other incomplete exact result fails."

The reference has about 150 changed lines, below the limit. The split and corrected runs, the gap and the field atoms stand in a small case of their own, because F-ENV has none.

## Tests and faults

**Whole modules, all passing** (cases, "s" skipped): `test_p96` 38, `test_deletion` 99, `test_bulk_delay_db` 15, `test_lifecycle` 39 (2 s), `test_restore` 67, `test_restore_assembly` 72 (34 s), `test_increment11c_db` 42, `test_long_text_index_db` 42 (2 s), `test_t145_db` 2 (small part), `test_log_custody` 9 (2 s, started by another test). Neighbours: `test_p82`, `test_p83` (2 s), `test_p87` (1 s), `test_p90`, `test_p97`, `test_p104`, `test_cli` (8 s), `test_daemon` (4 s), `test_credentials`, `test_archive_ops`, `test_backup` and `test_upgrade_source`.

No line of any log held payload. The restore modules and `test_p96` ran again after the last change of `src`. Two cases of `test_p74` stopped at a blocked socket; the other 17 passed.

**Faults.** 29 new ones in `tests/review_mutants.py` and three in a copy of the log check itself: all killed at the intended assertion. One more survived: it removed an owner condition of mine that the readability rule already enforces, so I removed the condition. The review's T145 fault dies in both T145 tests. Seven older faults were anchored again on the moved code and still die. `--check-anchors`: 5,012 definitions, 0 invalid.

**The review's probes.** Five of seven pass. The probe of a lost part now also gets the cause that the order asks for. The size probe encodes 80,000 rows without calling the list; the new test does the same through the list, and it fits.

**Changed expectations.** `test_p101_an_archive_part_changed_after_validation_is_refused` and `test_p101_a_damaged_destination_does_not_accuse_the_archive` name the cause. `test_rp100_the_status_names_what_a_later_tag_withholds` shares its second scope with the new test. Logs: `scratch/logs/` (`whole_*`, `last_*`, `faults*`, `probes*`).

## Open, and what did not run

- **F-B79-01 / F-B81-06:** the sentence above. Parts (a), (b) and (c) of T145 did not run. The plans of part (c) changed, so an earlier record of (c) no longer describes this test.
- **F-B81-09, a question:** each end of a worker leaves the known two failures as they are, so that text waits the same 4 seconds each time. As I read D4 §3.1, it lengthens the pause of the worker's start, not of the text. I changed nothing.
- **F-B81-07:** for a database dump the answer names the part without a cause. `pg_restore` does not tell whether the archive or the new database failed.
- **F-B81-03:** repeated full projections for each page of `deletion_status` stay, as the review noted.
- Points 1 to 3 of Amendment 7 are built elsewhere and touch `deletion.py`, `coordination.py` and `daemon.py`; the merge needs a run of `test_p96` and `test_deletion`.
- **Unix sockets are blocked here.** Not run: in `test_restore_assembly` `ArchiveRestoreCommands` (12) and the 22 `Physical*`, `Promoted*`, `Replica*`, `Terminal*`, `PreviewReference*`, `RestoreVersusRestart`, `RetainedPhysicalRestore`, `UnresolvedRestoreWithoutStandby` and `VoidedHistoricalCut` cases; `RealWorker`; `test_cli` `OwnerCLI`, `MissingEncoding`, `WrongEncoding`; `test_p83` `WireFaults`; `test_lifecycle` `SocketBarrier`; `test_daemon` `InitCase`, `SocketCases`; `test_p87` `StartedServerLog`; `test_p74` `test_BK6_known_configuration_replay_and_disable_at_the_gate` and `test_W67_capture_refusal_separates_the_commit_and_reply`.
- `ArchiveRestoreCommands` matters most of these: it runs the changed restore command as a process. `WorkerProcess` needs its long mode.

**Findings and null envelope.** Material findings: the T145 challenge above, and none besides; no agents were started. I ran synthetic software tests only and produced no scientific result. Examined: the nine points, their callers and tests. Not examined: large scale, a live host, the reference chunker files, the whole suite.

**Variants.** One repair, descended from the given folder and Codex's half-done edits; no selection among variants. The T145 reference was changed after I saw results, so it is no blind check: two plan sets were tried, because the Chinese rule cannot judge the phrases of the first; and two mistakes of mine were corrected from the text, the hit of a rendering whose original stays open, and the hand-made answer for the reference "42" beside "#". A reviewer should check these two against D4 §§9.1 and 10.

**Recorded tensions.** For T145 I relied on D2 §9.4 and D1 F-46. Searched: the B79 and B81 reviews, the P102 and P104 reports, D-248 and the T145 note. Found: F-B79-01, open, asserted by the outside AI reviews. Not reached: hosted issues and private discussions.

## Changed files (SHA-256, first 16)

In `src/upms`: `archive.py` aef7ceb029128f4c, `cli.py` 1efd421e068b1436, `daemon.py` 815627634235b0db, `deletion.py` 6b25596d81b4ed7e, `errors.py` 937866558e04dc55, `lifecycle.py` c2a35460fc9f0072, `restore.py` ff6231cce864b16b, `README.md` d5e7113862ecc31f.

In `tests`: `log_custody.py` 1a411f31e8b082b5, `review_mutants.py` 9ea2aca240e91383, `test_increment11c_db.py` c118b3e35b4e72b1, `test_lifecycle.py` cda8de196593a131, `test_log_custody.py` c3df209d9754cbb9, `test_long_text_index_db.py` e0cd81dc0f63c82d, `test_p96.py` 494e770421f9b76f, `test_restore.py` e44acbc6f01b40cb, `test_t145_db.py` b3ca33ef20cb04bf.

Full values: `scratch/logs/sha256.txt`.
