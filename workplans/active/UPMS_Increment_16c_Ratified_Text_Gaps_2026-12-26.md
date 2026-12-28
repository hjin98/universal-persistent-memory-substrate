# Increment 16c · What the ratified texts demand and F123 does not do

26 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · D4 and evidence · by Claude (AI, Opus 5.6), not an independent review. By reading only; no test was run. Lines are in F123 (`src/upms`, `tests`).

**Result:** nine gaps. One can lose a text, two can give a wrong statement, two leave the program closed or without a reply, and four are missing reports or tests. I found no leak outside the work now being built.

## Gaps, by consequence

| # | Amendment, place | The text asks | F123 does | Consequence | Repair |
| --- | --- | --- | --- | --- | --- |
| 1 | 8, T16 (a) U4 | After a restore, a cleaned or corrected text is served where a copy survives | `restore.py:1141, 1155` lists it as missing and never looks in the archive that the command has just written. The test calls this open and failing (`test_upgrade_serving.py:824`, F-B11-05) | **Loss** of the new text from the restored memory; the old text stays blocked | Large. Amendment 11 must first say which copies count |
| 2 | 19, "Protects now" | Each statement of protection rests on evidence of the file's presence and identity for that statement | `backup.py:2270, 2313` accepts a look up to 2 minutes old, and `1541` a full check up to 24 hours old if the listing is unchanged | **Wrong statement:** an archive since gone or changed still counts, with the time of the check. SERIOUS CHALLENGE F-RP51-01 is open | Medium to large, after a ruling (Amendment 23) |
| 3 | 14, §14.2 "The deadline" | A fence unfinished at 2 s gives `barrier_deadline_failed`, before any log failure | If both log reads fail on a retried `--reissue`, `restore.py:1539–1551` cannot find the new request's fence and answers `recovery_log_unavailable` (F-B55-10) | **Wrong answer:** the owner is not told that an old send may still be open. The restriction stands | Medium |
| 4 | 17, §14.4 step 3; C-14.4-14 | An entry proved unable to be applied keeps *its scope* closed | `restore.py:271` (raised at 1117, 1137, 1144, 1160) refuses the whole restore: recorded reading I-51, asserted by tests | No leak; one entry keeps the whole memory closed | Medium, or an owner's text for I-51 |
| 5 | 17, §14.4 step 3, `--reissue` | Before the disposition, report the blocked prerequisite | If a database read fails while the service's session lives, the raw error passes `daemon.py:1022` and `872–883`, and the connection closes without a reply | No loss: entry and hold stay. The owner learns no cause | Small |
| 6 | 10, §13.2 and I-5 | Every barrier reports its time to acknowledgement or failure, and apart: waiting, writing, commit to cleared fence | Only deletions store commit and acknowledgement times (`deletion.py:925, 1253`). Request, waiting and failure are not measured | Report missing; slow removals stay unseen | Medium |
| 7 | 14, W-66, W-67 | Named operations with key store, log copy and replica down alone, in pairs and together, with killed runs | Many cuts are tested (`test_p47.py`). By report P47F the full set was not run | Test missing | Large |
| 8 | 14, BK-10 (g) | Block the opening of the resolution's own result on a retry, then repair | Tested for the new request's result only (`test_increment16c5_round1.py:592`) | Test missing | Small |
| 9 | 12, W-57 | A search tagged `zh` finds a note corrected to `en` and one tagged `ko` | The code conforms (`search.py:1370, 1826`); no test or mutant has these notes | Test missing | Small |

## Being built now

- **15:** clock for keys and opened content (P55).
- **16:** overview and hidden changes (P49U).
- **14:** typed log failures (P54X).
- **20:** status times (P33R6).

## Not settled

- **20, §8.2.** `daemon.py:964` lists for repair only texts whose witness is the owner. I found no other witness in this slice, but did not trace every import.
- **14, start.** `daemon.py:660` calls an unnamed fault, such as one of the main database, `replica_unavailable`. I found no sentence that gives its code.
- **8, older archives.** I did not open the steps that bring their rows forward.

## What was examined

Amendments 14 to 20 are not in F123; I read them in the merged worktree. All eleven texts match their ratification records by hash. The numbers count changed passages and evidence rows, not single sentences; "about" marks an estimate.

| Amendment | Passages | Rows | Depth |
| --- | --- | --- | --- |
| 8 | 16 | 12 | Code and tests |
| 9 | 16 | 13 | Code and tests; A2, A3, A5, A7, A18 lightly |
| 10 | 11 | 13 | W-40, W-45 to W-55 mainly by their tests |
| 12 | 10 | 7 | Code and tests |
| 13 | about 25 | 8 | Code and tests |
| 14 | about 86 | 2 | Log code whole; small places not each traced |
| 15 | about 27 | about 30 | Text only |
| 16 | about 36 | 3 | Text only |
| 17 | 7 | 18 | Code and tests |
| 19 | about 27 | 0 new | Archive code; small places not each traced |
| 20 | 4 | 6 | Code and tests; status times left out |

Gaps can remain where the depth is limited. No judgment relied on D1 or D2.
